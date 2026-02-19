# har_to_k6.py
import json
import re
from typing import Dict, Any, List

# --- Fixed Input File Name ---
HAR_FILE_INPUT = "network_log.har"
K6_FILE_OUTPUT = "k6_script.js"
# -----------------------------

# Domains to ignore in URLs (case-insensitive)
IGNORED_PATTERNS = [
    r"google\.com",
    r"bing\.com",
    r"twitter\.com",
    r"facebook\.com",
    r"reddit\.com",
    r"linkedin\.com"
]
IGNORED_REGEX = re.compile("|".join(IGNORED_PATTERNS), re.IGNORECASE)


def normalize_headers(headers: List[Dict[str, str]]) -> Dict[str, str]:
    """
    Converts HAR header list to a k6-friendly dictionary (lowercase names),
    excluding common unwanted headers.
    """
    normalized = {}
    for header in headers:
        name = header.get('name', '').lower()
        value = header.get('value', '')
        # Exclude common, unwanted headers that k6 often handles automatically or causes issues
        if name and name not in ['cookie', 'host', ':authority', 'content-length', 'connection']:
            normalized[name] = value
    return normalized


def extract_k6_post_requests(file_path: str) -> List[Dict[str, Any]]:
    """
    Loads a HAR file, extracts, filters, and formats ALL relevant POST requests.
    """
    print(f"Processing HAR file: {file_path}")

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading {file_path}: {e}")
        return []

    k6_requests = []

    for entry in data.get('log', {}).get('entries', []):
        request = entry.get('request', {})
        method = request.get('method')
        url = request.get('url')

        # 1. Filter by Method (POST)
        if method != 'POST':
            continue

        # 2. Filter by Ignored Domains
        if IGNORED_REGEX.search(url):
            continue

        # 3. Extract Headers and Payload
        headers = normalize_headers(request.get('headers', []))
        post_data = request.get('postData', {})
        mime_type = post_data.get('mimeType', '')
        text_data = post_data.get('text', '')
        params_data = post_data.get('params', [])

        payload = None

        if 'application/json' in mime_type and text_data:
            # Treat as JSON payload
            try:
                # Store as a dictionary to be stringified later in the k6 script
                payload = json.loads(text_data)
            except json.JSONDecodeError:
                payload = text_data  # Fallback to raw text
        elif 'application/x-www-form-urlencoded' in mime_type and params_data:
            # Convert form parameters to a dictionary
            payload = {p['name']: p.get('value', '') for p in params_data}
        elif text_data:
            # Catch all for other text-based bodies (e.g., XML, plain text)
            payload = text_data

        # 4. Create the structured k6 request object
        k6_requests.append({
            'url': url,
            'method': method,
            'headers': headers,
            'payload': payload,
            'mimeType': mime_type
        })

    print(f"Extracted {len(k6_requests)} filtered POST requests from {file_path}.")
    return k6_requests


def create_k6_script(requests_list: List[Dict[str, Any]], filename: str):
    """
    Creates a simple k6 JavaScript file from the list of extracted requests.
    """
    if not requests_list:
        print(f"Skipping creation of {filename}: No requests to include.")
        return

    # k6 template structure
    k6_script = [
        "import http from 'k6/http';",
        "import { check } from 'k6';",
        "import { sleep } from 'k6';",
        "",
        "export const options = {",
        "  vus: 1, // Number of virtual users",
        "  duration: '10s', // Test duration",
        "  insecureSkipTLSVerify: true, // Useful for self-signed certs",
        "  thresholds: {",
        "    http_req_failed: ['rate<0.01'], // http errors should be less than 1%",
        "    http_req_duration: ['p(95)<2000'], // 95% of requests should be below 2s",
        "  },",
        "};",
        "",
        "export default function () {",
    ]

    for i, req in enumerate(requests_list):
        url = req['url']
        headers_json = json.dumps(req['headers'], indent=4)

        # Determine how to represent the payload in JS
        payload_js = 'null'

        if req['payload'] is not None:
            if isinstance(req['payload'], dict):
                # If payload is a dictionary (JSON or form data), stringify it in JS
                payload_js = f"JSON.stringify({json.dumps(req['payload'], indent=4)})"
            else:
                # If payload is a raw string (text/xml/etc.), escape it properly
                payload_js = json.dumps(req['payload'])

        # Add the k6 request logic
        k6_script.extend([
            f"  // Request #{i + 1}: POST to {url[:60].replace('`', '')}...",
            f"  const url{i + 1} = `{url}`;",  # Use backticks for URL for template string support
            f"  const payload{i + 1} = {payload_js};",
            f"  const params{i + 1} = {{",
            f"    headers: {headers_json.replace('\n', '\n      ')}",
            f"  }};",
            f"  const res{i + 1} = http.post(url{i + 1}, payload{i + 1}, params{i + 1});",
            f"  check(res{i + 1}, {{ 'Status is 200': (r) => r.status === 200 }});",
            f"  sleep(1);",  # Add a small delay between requests
            "",
        ])

    k6_script.append("}")

    # Write the script to a file
    with open(filename, 'w', encoding='utf-8') as f:
        f.write('\n'.join(k6_script))

    print(f"\nSuccessfully created k6 script: {filename}")
    print(f"Total requests added: {len(requests_list)}")


if __name__ == '__main__':
    print("=" * 60)
    print("HAR to K6 Script Converter")
    print(f"Input File: {HAR_FILE_INPUT}")
    print(f"Output File: {K6_FILE_OUTPUT}")
    print(f"Ignoring requests containing: {', '.join(p.strip(r'\.com') for p in IGNORED_PATTERNS)}")
    print("=" * 60)

    # 1. Process and extract all filtered POST requests
    requests_list = extract_k6_post_requests(HAR_FILE_INPUT)

    # 2. Create the k6 script
    create_k6_script(requests_list, K6_FILE_OUTPUT)