import ijson
import logging
import re
from urllib.parse import urlparse, parse_qs
from textwrap import dedent

from hartok6 import agno_gen_agent

logging.basicConfig(level=logging.INFO)

IGNORE_DOMAINS = ["google", "bing", "twitter", "facebook"]

TOKEN_PATTERNS = [
    re.compile(r'token=([a-zA-Z0-9\-_]+)'),
    re.compile(r'session[id|ID]=([a-zA-Z0-9\-_]+)'),
    re.compile(r'auth=([a-zA-Z0-9\-_]+)'),
    re.compile(r'Bearer\s+([a-zA-Z0-9\-_\.]+)'),
]

def extract_unique_elements(entry, seen_values):
    """
    Extract unique tokens/session IDs from request and response
    """
    unique_elements = {}
    request = entry.get('request', {})
    response = entry.get('response', {})

    url = request.get('url', '')
    if any(domain in url for domain in IGNORE_DOMAINS):
        return unique_elements

    # URL query params
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)
    for key, values in query_params.items():
        for v in values:
            if v not in seen_values:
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
                    if val not in seen_values:
                        unique_elements[f"{url}::postbody::match"] = val
                        seen_values.add(val)

    # Response body
    if 'text' in response.get('content', {}):
        body = response['content']['text']
        for pattern in TOKEN_PATTERNS:
            match = pattern.search(body)
            if match:
                val = match.group(1)
                if val not in seen_values:
                    unique_elements[f"{url}::body::match"] = val
                    seen_values.add(val)

    return unique_elements

def process_har_in_chunks(file_path, chunk_size=100):
    """
    Generator to yield HAR entries in chunks
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        entries = ijson.items(f, 'log.entries.item')
        chunk = []
        for i, entry in enumerate(entries, 1):
            chunk.append(entry)
            if i % chunk_size == 0:
                yield chunk
                chunk = []
        if chunk:
            yield chunk

def generate_k6_script_from_har(file_path, agno_gen_agent):
    """
    Main function: process HAR -> extract unique elements -> generate k6 script using agent
    """
    seen_values = set()
    all_unique_elements = {}
    script_chunks = []

    for chunk in process_har_in_chunks(file_path):
        # Extract unique elements
        for entry in chunk:
            uniques = extract_unique_elements(entry, seen_values)
            all_unique_elements.update(uniques)

        # Prepare minimal HAR data for agent prompt
        har_data_for_agent = []
        for entry in chunk:
            req = entry.get("request", {})
            res = entry.get("response", {})
            har_data_for_agent.append({
                "method": req.get("method"),
                "url": req.get("url"),
                "headers": {h["name"]: h["value"] for h in req.get("headers", [])},
                "body": req.get("postData", {}).get("text", None) if req.get("method")=="POST" else None,
                "status": res.get("status"),
                "response_body": res.get("content", {}).get("text", "")[:500]
            })

        # Send chunk to agent for k6 generation
        chunk_script = agno_gen_agent.run(har_data_for_agent)
        script_chunks.append(chunk_script.content)

    # Merge all chunks
    final_script = "\n".join(script_chunks)
    return final_script, all_unique_elements

# Usage
file_path = 'network_log1.har'
final_script, unique_elements = generate_k6_script_from_har(file_path, agno_gen_agent)

print("=== Extracted Unique Tokens / Session IDs ===")
for k, v in unique_elements.items():
    print(k, v)

print("\n=== Generated k6 Script ===")
print(final_script)
