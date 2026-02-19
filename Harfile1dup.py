# har_k6_deep_analysis.py
import json
import re
from typing import Dict, Any, List, Tuple, Set
from textwrap import dedent
from collections import OrderedDict
import copy

# --- Fixed Input File Names ---
HAR_FILE_1 = "network_log.har"
HAR_FILE_2 = "network_log1.har"
K6_FILE_OUTPUT = "k6_script_all_har1_requests.js"
# -----------------------------

# Domains to ignore in URLs (case-insensitive)
IGNORED_PATTERNS = [
    r"google\.com", r"bing\.com", r"twitter\.com", r"facebook\.com", r"google.co.in", r"connect.facebook.net",
    r"reddit\.com", r"linkedin\.com", r"google-analytics.com", r"googletagmanager.com", r"googleapis.com",
    r"googleads.g.doubleclick.net",
    r"\.png", r"\.jpg", r"\.gif", r"\.ico", r"\.woff2", r"\.svg", r"\.css"
]
IGNORED_REGEX = re.compile("|".join(IGNORED_PATTERNS), re.IGNORECASE)

# --- CORRELATION PATTERNS ---
# Heuristic patterns to identify potential dynamic data.
# KEY_PATTERNS checks for common names of dynamic fields.
KEY_PATTERNS = re.compile(
    r"session_id|sid|token|auth|bearer|api-key|csrf|xsrf|nonce|guid|uuid|user_id|device_id|transaction_id|client_id|request_id|anonymousId|messageId|replayid|sendMoneySessionId|gitSha|writeKey",
    re.IGNORECASE
)
# VALUE_PATTERNS checks for common formats of dynamic values.
VALUE_PATTERNS = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"  # UUID/GUID
    r"|ey[a-zA-Z0-9_-]{30,}"  # JWT Token (starts with 'ey')
    r"|[a-zA-Z0-9+/=]{20,}"  # General long base64/hash string (min length 20)
)
# ----------------------------

requests_map_1: Dict[Tuple, Dict[str, Any]] = {}


# --- CORE HAR PARSING FUNCTIONS (omitted for brevity, assume unchanged) ---

def normalize_payload(payload: Any) -> str:
    if isinstance(payload, dict):
        return json.dumps(payload, sort_keys=True)
    elif payload is not None:
        return str(payload)
    return ""


def normalize_headers(headers: List[Dict[str, str]]) -> Dict[str, str]:
    normalized = {}
    for header in headers:
        name = header.get('name', '').lower()
        value = header.get('value', '')
        if name and name not in ['cookie', 'host', ':authority', 'content-length', 'connection']:
            normalized[name] = value
    return normalized


def extract_k6_requests(file_path: str) -> Dict[Tuple[str, str, Tuple[Tuple[str, str], ...], str], Dict[str, Any]]:
    requests_map = OrderedDict()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading {file_path}: {e}")
        return {}

    for entry in data.get('log', {}).get('entries', []):
        request = entry.get('request', {})
        method = request.get('method', '').upper()
        url = request.get('url')

        if method not in ['POST', 'GET']: continue
        if IGNORED_REGEX.search(url): continue

        data_dict = {'url': url, 'method': method}
        headers_dict = normalize_headers(request.get('headers', []))
        data_dict['headers'] = headers_dict

        payload = None
        normalized_payload_str = ""

        if method == 'POST':
            post_data = request.get('postData', {})
            text_data = post_data.get('text', '')
            if text_data:
                try:  # Assume JSON first
                    payload = json.loads(text_data)
                except json.JSONDecodeError:
                    payload = text_data  # Fallback to raw text
            normalized_payload_str = normalize_payload(payload)

        data_dict['payload'] = payload

        headers_tuple = tuple(sorted(data_dict['headers'].items()))
        comparison_key = (url, method, headers_tuple, normalized_payload_str)

        if comparison_key not in requests_map:
            requests_map[comparison_key] = data_dict

    return requests_map


# --- MODIFIED DEEP CORRELATION ANALYSIS FUNCTION ---

def traverse_payload(data: Any, findings: set, path: str = ""):
    """
    Recursively traverses a JSON payload to find correlation markers, including the actual value.
    """
    if isinstance(data, dict):
        for key, value in data.items():
            current_path = f"{path}.{key}" if path else key
            finding_type = None

            # 1. Check if the Key name suggests a dynamic ID (e.g., 'anonymousId')
            if KEY_PATTERNS.search(key):
                finding_type = "Payload Key"
            # 2. Check if the Value format suggests a dynamic ID (e.g., long hash)
            elif isinstance(value, str) and VALUE_PATTERNS.search(value):
                finding_type = "Payload Value"

            if finding_type:
                # Format the value for the report, truncating long strings
                value_str = str(value)
                if len(value_str) > 50:
                    truncated_value = value_str[:47] + "..."
                else:
                    truncated_value = value_str

                # Use a consistent format: Marker Type: 'Path/Key' = 'Value'
                findings.add(f"{finding_type}: '{current_path}' = '{truncated_value}'")

            # Recurse into nested structures
            traverse_payload(value, findings, current_path)
    elif isinstance(data, list):
        for i, item in enumerate(data):
            traverse_payload(item, findings, f"{path}[{i}]")


def analyze_for_correlation(request_details: Dict[str, Any]) -> List[str]:
    """
    Analyzes request headers, URL, and payload (keys and values) for potential correlation data.
    """
    findings = set()

    # 1. Check URL (path and query parameters)
    if KEY_PATTERNS.search(request_details['url']):
        # Simple detection for URL, hard to extract the exact value without URL parsing
        findings.add("URL Path/Query (Contains ID Name)")

    # 2. Check Headers (name and value)
    for name, value in request_details['headers'].items():
        finding_type = None

        # Check if the Header Name is a dynamic ID name
        if KEY_PATTERNS.search(name):
            finding_type = "Header Name"
        # Check if the Header Value format is a dynamic ID
        elif isinstance(value, str) and VALUE_PATTERNS.search(value):
            finding_type = "Header Value"

        if finding_type:
            # Format the value for the report
            value_str = str(value)
            if len(value_str) > 50:
                truncated_value = value_str[:47] + "..."
            else:
                truncated_value = value_str

            findings.add(f"{finding_type} (for key '{name}'): '{truncated_value}'")

    # 3. Check Payload (keys and values, recursively)
    if request_details['method'] == 'POST' and request_details['payload']:
        traverse_payload(request_details['payload'], findings)

    return sorted(list(findings))


# --- MODIFIED REPORTING & K6 GENERATION (omitted for brevity, assume unchanged) ---

def get_unique_diff_details(key1: Tuple, requests_map2: Dict) -> str:
    url1, method1, headers_tuple1, payload_str1 = key1
    url_method_match_keys = [k for k in requests_map2.keys() if k[0] == url1 and k[1] == method1]
    if not url_method_match_keys:
        return f"Primary difference: Request URL/Method not found in {HAR_FILE_2}."
    key2 = url_method_match_keys[0]
    payload_str2 = key2[3]
    if payload_str1 != payload_str2:
        return "Payload content differs."
    return "Header content differs."


def print_correlatable_report(unique_to_har1_keys: Set[Tuple], requests_map2: Dict):
    correlatable_requests = []

    for key in unique_to_har1_keys:
        req_details = requests_map_1[key]
        correlation_findings = analyze_for_correlation(req_details)

        if correlation_findings:
            diff_details = get_unique_diff_details(key, requests_map2)
            correlatable_requests.append({
                'details': req_details,
                'diff': diff_details,
                'findings': correlation_findings
            })

    print("\n" + "=" * 80)
    print(f"FILTERED REPORT: UNIQUE REQUESTS WITH POTENTIAL CORRELATION DATA (Total: {len(correlatable_requests)})")
    print("=" * 80)

    with open("sample.txt", "w", encoding="utf-8") as f:
        if not correlatable_requests:
            f.write("    (No unique requests found matching common ID/Token/Session patterns.)\n")
        else:
            for i, item in enumerate(correlatable_requests):
                f.write(f"    {i + 1}. [{item['details']['method']}] {item['details']['url']}\n")
                f.write(f"       -> Uniqueness Reason: {item['diff']}\n")
                f.write(f"       -> Correlation Markers Found:\n")
                for finding in item['findings']:
                    f.write(f"         - {finding}\n")


def create_k6_script_all_har1(requests_map: Dict, filename: str):
    requests_list = list(requests_map.values())
    if not requests_list: return

    k6_script = [
        "import http from 'k6/http';",
        "import { check, group, sleep } from 'k6';",
        "\n// --- K6 SCRIPT OPTIONS ---\nexport const options = { /* ... */ };",
        "\n// --- MAIN DEFAULT FUNCTION (ALL HAR 1 Requests, excluding ignored URLs) ---",
        "export default function () {",
        "  group('Full Workflow from HAR 1 (Static Playback)', function () {",
    ]

    for i, req in enumerate(requests_list):
        url, method = req['url'], req['method']
        headers_js = json.dumps(req['headers'], indent=4).replace('\n', '\n        ')

        k6_script.append(f"\n    // Request #{i + 1}: {method} {url[:60].replace('`', '')}...")
        k6_script.append(f"    let url{i + 1} = `{url}`;")
        k6_script.append(f"    let params{i + 1} = {{ headers: {headers_js} }};")

        if method == 'POST':
            payload_js = 'null'
            if req['payload'] is not None:
                # Use request payload directly
                payload_js = f"JSON.stringify({json.dumps(req['payload'], indent=4)})" if isinstance(req['payload'],
                                                                                                     dict) else json.dumps(
                    req['payload'])
            k6_script.append(f"    let payload{i + 1} = {payload_js};")
            k6_script.append(f"    let res{i + 1} = http.post(url{i + 1}, payload{i + 1}, params{i + 1});")
        else:  # GET
            k6_script.append(f"    let res{i + 1} = http.get(url{i + 1}, params{i + 1});")

        k6_script.extend([
            f"    check(res{i + 1}, {{ 'status is 200': (r) => r.status === 200 }});",
            "    sleep(1);",
        ])

    k6_script.append("  });\n}")

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(dedent('\n'.join(k6_script)))

    print(f"\nSuccessfully created k6 script: {filename}")


if __name__ == '__main__':
    print("=" * 60)
    print("HAR ANALYSIS: DEEP CORRELATION IDENTIFICATION")
    print(f"HAR Source 1: {HAR_FILE_1}")
    print(f"HAR Source 2: {HAR_FILE_2}")
    print("=" * 60)

    # 1. Process and extract requests
    requests_map_1 = extract_k6_requests(HAR_FILE_1)
    requests_map_2 = extract_k6_requests(HAR_FILE_2)
    globals()['requests_map_1'] = requests_map_1

    # 2. Comparison Logic
    set1 = set(requests_map_1.keys())
    set2 = set(requests_map_2.keys())
    unique_to_har1_keys = set1 - set2

    # 3. Filter and Print the unique elements that likely contain dynamic data
    print_correlatable_report(unique_to_har1_keys, requests_map_2)

    # 4. Create the K6 script using ALL requests from HAR 1
    create_k6_script_all_har1(requests_map_1, K6_FILE_OUTPUT)