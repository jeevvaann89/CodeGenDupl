import json
import ijson
import logging
import re
import os
from dotenv import load_dotenv
from urllib.parse import urlparse, parse_qs
from textwrap import dedent
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI

# --- Configuration and Agent Setup ---

logging.basicConfig(level=logging.INFO)

# Load environment variables for Azure OpenAI keys
load_dotenv()
azure_openai_api_key_gpt4 = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint_gpt4 = os.getenv('AZURE_OPENAI_ENDPOINT')

# 🛑 FIX: Expanded list to filter out common tracking/ad domains
IGNORE_DOMAINS = ["google", "bing", "twitter", "facebook", "amplitude.com", "linkedin.com", "taboola.com", "reddit.com",
                  "getrockerbox.com"]

TOKEN_PATTERNS = [
    re.compile(r'token=([a-zA-Z0-9\-_]+)'),
    re.compile(r'session[id|ID]=([a-zA-Z0-9\-_]+)'),
    re.compile(r'auth=([a-zA-Z0-9\-_]+)'),
    re.compile(r'Bearer\s+([a-zA-Z0-9\-_\.]+)'),
]

# --- Agno Agent Definition (Unchanged) ---

agno_gen_agent = AgnoAgent(
    model=AzureOpenAI(
        azure_endpoint=azure_openai_endpoint_gpt4,
        api_key=azure_openai_api_key_gpt4,
        id='gpt-4o',
        api_version='2024-08-01-preview'),
    markdown=True,
    instructions=dedent("""
    Core Task: Transform the provided raw HAR entries into a single, complete, production-ready k6 script.

    Imports:
    CRITICAL: Ensure the script includes the following standard and advanced imports:
    import http from 'k6/http';
    import { check, group, sleep } from 'k6';
    import { SharedArray } from 'k6/data';
    import { parseHTML } from 'k6/html';

    Options & Structure:
    Include a robust options block with standard three-stage ramp-up, steady-load (e.g., 5 min), and ramp-down profile.
    Include thresholds for common metrics (e.g., http_req_failed < 1%, http_req_duration{p95} < 500ms).
    Use the group() function to logically organize major user steps.

    Correlation Logic (The priority):
    Examine the provided HAR entries and DETECTED CORRELATION CANDIDATES.
    CRITICAL: Implement correlation logic based on the response's MIME type:
    1.  If the response is application/json: Use response.json().key for extraction.
    2.  If the response is text/html: Use parseHTML(response.body).find('selector').attr('value') for form fields/elements, or use response.body.match(/regex/) to extract tokens embedded in JavaScript or hidden fields.
    3.  If a Login sequence is present, extract and store the authentication token/session cookie for subsequent requests.

    Filtering & Optimization:
    Filter out all requests for static assets (images, fonts, CSS, JavaScript, etc.) and ignore entries from IGNORE_DOMAINS.
    Use sleep() calls (1 to 5 seconds) after every meaningful user action.

    Validation & Checks:
    Implement check() calls for every meaningful HTTP request.
    Each check must validate the HTTP status code (e.g., 200) AND verify the presence of a key element in the response body.

    Code Quality:
    Add clear comments to describe the purpose of each step, the extraction logic, and the payload construction.
    Use let or const for all variables, ensuring clean scoping.
    """).strip(),
)


# --- HAR Processing Functions ---

def extract_unique_elements(entry, seen_values):
    """
    Extract unique tokens/session IDs from request and response
    """
    unique_elements = {}
    request = entry.get('request', {})
    response = entry.get('response', {})

    url = request.get('url', '')
    # Check if the URL belongs to any domain that should be ignored
    if any(domain in url for domain in IGNORE_DOMAINS):
        return unique_elements

    # URL query params
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)
    for key, values in query_params.items():
        for v in values:
            if v and v not in seen_values:
                unique_elements[f"{url}::param::{key}"] = v
                seen_values.add(v)

    # Request headers
    for header in request.get('headers', []):
        hname = header.get('name', '').lower()
        hvalue = header.get('value', '')
        if any(x in hname for x in ['token', 'auth', 'session']):
            if hvalue and hvalue not in seen_values:
                unique_elements[f"{url}::header::{hname}"] = hvalue
                seen_values.add(hvalue)

    # POST body
    if request.get("method") == "POST":
        body = request.get("postData", {}).get("text", None)
        if body:
            for pattern in TOKEN_PATTERNS:
                match = pattern.search(body)
                if match:
                    val = match.group(1)
                    if val and val not in seen_values:
                        unique_elements[f"{url}::postbody::match"] = val
                        seen_values.add(val)

    # Response body
    if 'text' in response.get('content', {}):
        body = response['content']['text']
        for pattern in TOKEN_PATTERNS:
            match = pattern.search(body)
            if match:
                val = match.group(1)
                if val and val not in seen_values:
                    unique_elements[f"{url}::body::match"] = val
                    seen_values.add(val)

    return unique_elements


def process_har_in_chunks(file_path, chunk_size=100):
    """
    Generator to yield HAR entries in chunks
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # Use ijson for streaming large files efficiently
            entries = ijson.items(f, 'log.entries.item')
            chunk = []
            for i, entry in enumerate(entries, 1):
                chunk.append(entry)
                if i % chunk_size == 0:
                    yield chunk
                    chunk = []
            if chunk:
                yield chunk
    except FileNotFoundError:
        logging.error(f"Error: The HAR file '{file_path}' was not found.")
        return
    except Exception as e:
        logging.error(f"Error reading HAR file: {e}")
        return


def generate_k6_script_from_har(file_path, agno_gen_agent):
    """
    Main function: process HAR -> extract unique elements -> generate k6 script using agent
    """
    seen_values = set()
    all_unique_elements = {}

    all_har_data_for_agent = []

    # Process HAR file once to extract correlation candidates and minimal request metadata
    for chunk in process_har_in_chunks(file_path, chunk_size=500):

        for entry in chunk:
            uniques = extract_unique_elements(entry, seen_values)
            all_unique_elements.update(uniques)

            req = entry.get("request", {})
            res = entry.get("response", {})

            # Filter out known static assets and IGNORE_DOMAINS
            url = req.get('url', '')
            if any(domain in url for domain in IGNORE_DOMAINS) or url.lower().endswith(
                    ('.css', '.js', '.png', '.jpg', '.gif', '.svg', '.ico', '.webp', '.woff', '.ttf', '.eot')):
                continue

            # --- MINIMAL INPUT PER ENTRY ---
            har_data_for_agent = {
                "method": req.get("method"),
                "url": url,
                "status": res.get("status"),
                "mimeType": res.get("content", {}).get("mimeType"),
                "post_body_present": bool(req.get("postData", {}).get("text", None)),
                "relevant_headers": [h["name"] for h in req.get("headers", []) if
                                     h["name"].lower() in ['authorization', 'content-type', 'cookie', 'referer']],
            }
            all_har_data_for_agent.append(har_data_for_agent)
            # ---------------------------------------------

    # --- Final Agent Execution ---

    # 1. Combine HAR data and correlation findings into a single, optimized prompt

    correlation_data_str = "DETECTED CORRELATION CANDIDATES (VALUE::SOURCE):\n"
    if all_unique_elements:
        # Pass the detected unique elements as a compact JSON block
        correlation_data_str += json.dumps(all_unique_elements, indent=2)
    else:
        correlation_data_str += "No dynamic correlation candidates were found."

    # Send the list of MINIMAL requests + correlation findings to the agent
    agent_input_content = f"FILTERED HAR ENTRIES (REQUESTS ONLY):\n{json.dumps(all_har_data_for_agent, indent=2)}\n\n{correlation_data_str}"

    logging.info(f"Sending {len(all_har_data_for_agent)} filtered requests and correlation hints to Agno Agent...")
    response = agno_gen_agent.run(agent_input_content)

    # 2. Extract and Clean Output
    final_script = response.content

    # Cleanup logic (stripping markdown fences)
    if final_script.startswith("```"):
        final_script = final_script.split("\n", 1)[1]
        if final_script.strip().endswith("```"):
            final_script = "\n".join(final_script.split("\n")[:-1])

    return final_script, all_unique_elements


# --- Usage ---

file_path = 'network_log1.har'

# Run the main generation function
final_script, unique_elements = generate_k6_script_from_har(file_path, agno_gen_agent)

print("=== Extracted Unique Tokens / Session IDs (Filtered) ===")
for k, v in unique_elements.items():
    print(f"Key: {k}\nValue: {v}\n---")

print("\n=== Generated k6 Script ===")
print(final_script)

# Save the final script
output_file = "final_k6_script.js"
with open(output_file, "w", encoding="utf-8") as f:
    f.write(final_script)
print(f"\n✅ Final structured K6 script saved to: {output_file}")