import os
import re
import json
from textwrap import dedent
from typing import Dict, Any, List, Tuple, Union
from dotenv import load_dotenv
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI

# ----------------------------
# Load environment variables
# ----------------------------
load_dotenv()
azure_openai_api_key_gpt4 = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint_gpt4 = os.getenv('AZURE_OPENAI_ENDPOINT')

# ----------------------------
# Config
# ----------------------------
HAR_FILE_1 = "network_log.har"
HAR_FILE_2 = "network_log1.har"
K6_FILE_OUTPUT = "k6_script_correlated.js"
IGNORED_PATTERNS = [
    r"google\.com", r"bing\.com", r"twitter\.com", r"facebook\.com", r"reddit\.com",
    r"linkedin\.com", r"google-analytics.com", r"googletagmanager.com",
    r"\.css", r"\.png", r"\.jpg", r"\.gif", r"\.ico", r"\.woff2", r"\.svg"
]
IGNORED_REGEX = re.compile("|".join(IGNORED_PATTERNS), re.IGNORECASE)

# ----------------------------
# Global Stores
# ----------------------------
FINAL_CORRELATION_MAP: Dict[str, Dict[str, Any]] = {}
requests_map_1: Dict[Tuple, Dict[str, Any]] = {}  # HAR1 request uniqueness map

# ----------------------------
# AGNO AGENT SETUP
# ----------------------------
agno_gen_agent = AgnoAgent(
    model=AzureOpenAI(
        azure_endpoint=azure_openai_endpoint_gpt4,
        api_key=azure_openai_api_key_gpt4,
        id='gpt-4o',
        api_version='2024-08-01-preview'
    ),
    markdown=True,
    instructions=dedent("""
    You are an automated correlation agent.
    Task:
    - Analyze the HTTP response of a request.
    - Identify the first occurrence of any dynamic value (IDs, tokens, UUIDs, session IDs, etc.).
    - Generate a correlation regular expression to extract this value in future requests.
    - Output in JSON format:
        {
            "key_name": "name of the field or description",
            "example_value": "first occurrence found",
            "regex": "regular expression to extract dynamically"
        }
    - Only output the first occurrence per unique field.
    """)
)

# ----------------------------
# Utilities
# ----------------------------
def normalize_headers(headers: List[Dict[str, str]]) -> Dict[str, str]:
    """Convert list of headers from HAR into dict"""
    return {h['name'].lower(): h['value'] for h in headers}

def normalize_payload(payload: Union[str, Dict, None]) -> str:
    """Convert payload to JSON string for comparison"""
    if not payload:
        return ""
    if isinstance(payload, str):
        return payload
    return json.dumps(payload, sort_keys=True)

# ----------------------------
# HAR Parsing
# ----------------------------
def extract_requests_from_har(file_path: str) -> Dict[Tuple, Dict[str, Any]]:
    """Extract normalized requests from HAR file"""
    req_map = {}
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return req_map

    for entry in data.get('log', {}).get('entries', []):
        request = entry.get('request', {})
        method = request.get('method', '').upper()
        url = request.get('url')

        if IGNORED_REGEX.search(url):
            continue

        headers = normalize_headers(request.get('headers', []))
        post_data = request.get('postData', {}).get('text', None)
        payload = None
        if post_data:
            try:
                payload = json.loads(post_data)
            except:
                payload = post_data

        key = (url, method, tuple(sorted(headers.items())), normalize_payload(payload))
        req_map[key] = {
            "url": url,
            "method": method,
            "headers": headers,
            "payload": payload
        }
    return req_map

def extract_responses_from_har(file_path: str) -> Dict[Tuple, str]:
    """Map each request key to its corresponding response body"""
    response_map = {}
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return {}

    for entry in data.get('log', {}).get('entries', []):
        request = entry.get('request', {})
        method = request.get('method', '').upper()
        url = request.get('url')

        if IGNORED_REGEX.search(url):
            continue

        headers_tuple = tuple(sorted(normalize_headers(request.get('headers', [])).items()))
        post_data = request.get('postData', {}).get('text', None)
        payload = None
        if post_data:
            try:
                payload = json.loads(post_data)
            except:
                payload = post_data
        key = (url, method, headers_tuple, normalize_payload(payload))

        content = entry.get('response', {}).get('content', {})
        response_text = content.get('text', "")
        response_map[key] = response_text

    return response_map

# ----------------------------
# AgnoAgent Correlation Extraction
# ----------------------------
def analyze_response_with_agno(request_details: Dict[str, Any], response_body: str):
    """Send request + response to AgnoAgent to extract dynamic correlation"""
    input_text = f"""
    Request Method: {request_details['method']}
    Request URL: {request_details['url']}
    Headers: {json.dumps(request_details['headers'], indent=2)}
    Payload: {json.dumps(request_details['payload'], indent=2) if request_details['payload'] else None}

    HTTP Response Body:
    {response_body[:5000]}
    """
    try:
        return agno_gen_agent.run(input_text)
    except Exception as e:
        return f"Error: {e}"

# ----------------------------
# Main Flow
# ----------------------------
if __name__ == '__main__':
    # 1. Extract requests and responses
    requests_map_1 = extract_requests_from_har(HAR_FILE_1)
    requests_map_2 = extract_requests_from_har(HAR_FILE_2)
    responses_map_1 = extract_responses_from_har(HAR_FILE_1)

    # 2. Identify unique requests in HAR1
    unique_keys = set(requests_map_1.keys()) - set(requests_map_2.keys())

    print("\n--- UNIQUE REQUESTS IN HAR1 ---\n")
    for key in unique_keys:
        req = requests_map_1[key]
        print(f"[{req['method']}] {req['url']}")

    # 3. Run AgnoAgent on unique requests
    print("\n--- AGNOAGENT CORRELATION EXTRACTION ---\n")
    for key in unique_keys:
        req_details = requests_map_1[key]
        resp_body = responses_map_1.get(key, "")
        if resp_body:
            agno_output = analyze_response_with_agno(req_details, resp_body)
            print(f"[{req_details['method']}] {req_details['url']}")
            print(agno_output)
            print("-" * 80)
