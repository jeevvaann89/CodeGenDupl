import os
import json
import logging
from pathlib import Path
from itertools import islice
from typing import Any, Dict, List, Tuple
from collections import OrderedDict
from textwrap import dedent
from dotenv import load_dotenv

from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()
AZURE_OPENAI_KEY = os.getenv('AZURE_OPENAI_KEY')
AZURE_OPENAI_ENDPOINT = os.getenv('AZURE_OPENAI_ENDPOINT')

IGNORE_DOMAINS = ["google", "bing", "twitter", "facebook", "amplitude.com",
                  "linkedin.com", "taboola.com", "reddit.com", "getrockerbox.com",
                  "analytics.js", "segment.com", "patchright-init-script-inject.internal"]

# Regex patterns for finding correlation keys/values in responses
import re
KEY_PATTERNS = re.compile(r'(token|session|auth|anonymousId|messageId)', re.I)
VALUE_PATTERNS = re.compile(r'([a-zA-Z0-9\-_]{8,})')

IGNORED_REGEX = re.compile(r'(' + '|'.join([re.escape(d) for d in IGNORE_DOMAINS]) + r')')

# --- Helper Functions ---
def normalize_headers(headers: List[Dict[str, str]]) -> Dict[str, str]:
    normalized = {}
    for header in headers:
        name = header.get('name', '').lower()
        value = header.get('value', '')
        if name and name not in ['cookie', 'host', ':authority', 'content-length', 'connection']:
            normalized[name] = value
    return normalized

def normalize_payload(payload: Any) -> str:
    if payload is None:
        return ""
    if isinstance(payload, dict):
        return json.dumps(payload, sort_keys=True)
    if isinstance(payload, list):
        return json.dumps(payload)
    return str(payload)

# --- Extract responses instead of requests ---
def extract_responses(file_path: str) -> List[Dict[str, Any]]:
    responses_list = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logger.error(f"Error loading {file_path}: {e}")
        return []

    for entry in data.get('log', {}).get('entries', []):
        response = entry.get('response', {})
        url = entry.get('request', {}).get('url', '')
        if IGNORED_REGEX.search(url):
            continue

        content = response.get('content', {}).get('text', '')
        if content:
            try:
                payload = json.loads(content)
            except json.JSONDecodeError:
                payload = content  # Keep as string if not JSON
            responses_list.append({
                'url': url,
                'status': response.get('status'),
                'payload': payload
            })
    return responses_list

def traverse_response(data: Any, findings: set, path: str = ""):
    if isinstance(data, dict):
        for key, value in data.items():
            current_path = f"{path}.{key}" if path else key
            if KEY_PATTERNS.search(key):
                findings.add(f"Response Key: '{current_path}'")
            if isinstance(value, str) and VALUE_PATTERNS.search(value):
                findings.add(f"Response Value (for key '{current_path}')")
            traverse_response(value, findings, current_path)
    elif isinstance(data, list):
        for i, item in enumerate(data):
            traverse_response(item, findings, f"{path}[{i}]")

def analyze_responses_for_correlation(response_details: Dict[str, Any]) -> List[str]:
    findings = set()
    if response_details['payload']:
        traverse_response(response_details['payload'], findings)
    return sorted(list(findings))

# --- AgnoAgent Setup ---
def setup_agno_agent():
    if not AZURE_OPENAI_KEY or not AZURE_OPENAI_ENDPOINT:
        logger.error("Azure OpenAI environment variables not set.")
        return None

    instructions = dedent("""
    Core Task: You are an expert Performance Engineering Agent.
    Analyze HAR file responses for dynamic/session-specific values,
    produce correlation rules for load testing (k6 regex/JSONPath),
    and prioritize markers from the provided sample.
    """)
    agno_agent = AgnoAgent(
        model=AzureOpenAI(
            azure_endpoint=AZURE_OPENAI_ENDPOINT,
            api_key=AZURE_OPENAI_KEY,
            id='gpt-4o',
            api_version='2024-08-01-preview'),
        markdown=True,
        instructions=instructions
    )
    return agno_agent

# --- Chunk generator ---
def chunk_responses(responses: List[Dict[str, Any]], chunk_size: int = 10):
    it = iter(responses)
    while chunk := list(islice(it, chunk_size)):
        yield chunk

# --- Main Execution ---
def main():
    BASE_DIR = Path(__file__).resolve().parent
    HAR_FILE = BASE_DIR / "network_log.har"
    SAMPLE_FILE = BASE_DIR / "sample.txt"

    try:
        with open(SAMPLE_FILE, 'r', encoding='utf-8') as f:
            sample_content = f.read()
    except Exception as e:
        logger.error(f"Failed to read sample file: {e}")
        return

    agno_agent = setup_agno_agent()
    if not agno_agent:
        return

    all_responses = extract_responses(HAR_FILE)
    if not all_responses:
        logger.error("No valid responses found in HAR file.")
        return

    for i, chunk in enumerate(chunk_responses(all_responses, chunk_size=10), start=1):
        findings_text = []
        for resp in chunk:
            markers = analyze_responses_for_correlation(resp)
            if markers:
                findings_text.append(f"URL: {resp['url']}\nMarkers: {', '.join(markers)}\n")

        agent_input = f"""
        Analyze HAR response chunk #{i} for correlation markers.

        --- Sample Correlation Candidates ---
        {sample_content}
        --- END Sample Correlation Candidates ---

        --- HAR Response Chunk Analysis ---
        {''.join(findings_text)}
        """

        try:
            result = agno_agent.run(agent_input)
            print(f"Chunk #{i} result:\n{result}\n{'-'*50}")
        except Exception as e:
            print(f"Error processing chunk #{i}: {e}")

if __name__ == "__main__":
    main()
