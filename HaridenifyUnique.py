# har_advanced_comparator.py
import json
from typing import Set, Dict, Any, Tuple, List

# --- Fixed Input File Names ---
HAR_FILE_1 = "network_log.har"
HAR_FILE_2 = "network_log1.har"
# -----------------------------

# Domains to ignore in URLs (case-insensitive)
IGNORED_DOMAINS = ["google", "bing", "twitter", "facebook", "reddit", "linkedin"]


def normalize_headers(headers: List[Dict[str, str]]) -> Tuple[str, ...]:
    """
    Takes a list of header dicts and converts them into a sorted, consistent tuple
    of (name:value) strings for reliable comparison.

    Args:
        headers: The list of headers from the HAR entry.

    Returns:
        A tuple of strings suitable for use as a dictionary key or set element.
    """
    # Create (name:value) tuples, convert names to lowercase, sort them
    # and then join them into a tuple of strings for hashability.
    normalized = []
    for header in headers:
        name = header.get('name', '').lower()
        value = header.get('value', '')
        normalized.append(f"{name}:{value}")

    return tuple(sorted(normalized))


def load_har_post_requests(file_path: str) -> Dict[str, Dict[str, Any]]:
    """
    Loads a HAR file and extracts a dictionary of unique POST requests,
    filtering out specific domains.

    Returns:
        A dictionary where keys are the unique URL and values are
        a dict containing 'url', 'method', and normalized 'headers'.
    """
    print(f"Loading POST requests from {file_path}...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading {file_path}: {e}")
        return {}

    requests_data = {}

    try:
        entries = data.get('log', {}).get('entries', [])
    except AttributeError:
        print(f"Error: Invalid HAR structure in {file_path}.")
        return {}

    for entry in entries:
        request = entry.get('request', {})
        method = request.get('method')
        url = request.get('url')

        # 1. Filter by Method (POST)
        if method != 'POST':
            continue

        # 2. Filter by Ignored Domains
        is_ignored = False
        lower_url = url.lower()
        for domain in IGNORED_DOMAINS:
            if domain in lower_url:
                is_ignored = True
                break

        if is_ignored:
            continue

        # 3. Extract and Normalize Headers
        headers = normalize_headers(request.get('headers', []))

        # Use the URL as the unique identifier key
        # Store the URL, method, and normalized headers
        requests_data[url] = {
            'url': url,
            'method': method,
            'headers': headers
        }

    print(f"Found {len(requests_data)} unique POST requests (excluding ignored domains) in {file_path}.")
    return requests_data


def compare_har_files(har1_path: str, har2_path: str):
    """
    Compares two HAR files focusing on unique POST requests and differences in headers and URL.
    """
    requests_data1 = load_har_post_requests(har1_path)
    requests_data2 = load_har_post_requests(har2_path)

    # Convert the URLs to sets for quick comparison
    urls1 = set(requests_data1.keys())
    urls2 = set(requests_data2.keys())

    # --- Find Unique URLs (Requests) ---
    unique_urls_1 = urls1 - urls2
    unique_urls_2 = urls2 - urls1

    # --- Find Requests Common by URL, but different in Headers ---
    common_urls = urls1 & urls2

    unique_in_headers_1 = []
    unique_in_headers_2 = []

    for url in common_urls:
        headers1 = requests_data1[url]['headers']
        headers2 = requests_data2[url]['headers']

        if headers1 != headers2:
            # If headers are different, consider it a unique request difference
            # For simplicity, we'll list the request under both categories to show the difference
            unique_in_headers_1.append(url)
            unique_in_headers_2.append(url)

    print("\n" + "=" * 80)
    print(f"HAR POST Request Comparison Summary (Ignoring: {', '.join(IGNORED_DOMAINS)})")
    print("=" * 80)
    print(f"File 1: {har1_path} | Total Filtered POST Requests: {len(requests_data1)}")
    print(f"File 2: {har2_path} | Total Filtered POST Requests: {len(requests_data2)}")
    print(f"Requests Common by URL: {len(common_urls)}")
    print("=" * 80)

    # --- Unique URLs in HAR 1 ---
    print(f"\n[UNIQUE URLS] Requests UNIQUE to {har1_path} ({len(unique_urls_1)} total):")
    if unique_urls_1:
        for url in sorted(list(unique_urls_1)):
            print(f"- POST {url}")
            print(f"  > Headers: {len(requests_data1[url]['headers'])} pairs.")
    else:
        print("None.")

    # --- Unique URLs in HAR 2 ---
    print(f"\n[UNIQUE URLS] Requests UNIQUE to {har2_path} ({len(unique_urls_2)} total):")
    if unique_urls_2:
        for url in sorted(list(unique_urls_2)):
            print(f"- POST {url}")
            print(f"  > Headers: {len(requests_data2[url]['headers'])} pairs.")
    else:
        print("None.")

    print("\n" + "-" * 80)
    print(f"[HEADER DIFFERENCES] POST Requests with the same URL but UNIQUE Headers:")
    print(f"Total Found: {len(unique_in_headers_1)}")
    print("-" * 80)

    if unique_in_headers_1:
        for url in sorted(list(set(unique_in_headers_1))):
            print(f"\n- POST {url}")

            # Print Headers from File 1
            headers1 = requests_data1[url]['headers']
            print(f"  > {har1_path} Headers ({len(headers1)} pairs):")
            for h in headers1:
                print(f"    - {h}")

            # Print Headers from File 2
            headers2 = requests_data2[url]['headers']
            print(f"  > {har2_path} Headers ({len(headers2)} pairs):")
            for h in headers2:
                print(f"    - {h}")
    else:
        print("None.")


if __name__ == '__main__':
    # Print the files being compared
    print(f"File 1: {HAR_FILE_1}")
    print(f"File 2: {HAR_FILE_2}")

    compare_har_files(HAR_FILE_1, HAR_FILE_2)