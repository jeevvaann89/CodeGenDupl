import re
import json
from urllib.parse import urlparse, parse_qs
from collections import defaultdict

def read_requests_from_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    chunks = re.split(r'\n\s*(?=\d+\.\s\[[A-Z]+\])', content)
    requests = []

    for chunk in chunks:
        if not chunk.strip():
            continue

        # --- Request Number, Method, URL ---
        number_match = re.match(r'(\d+)\.\s', chunk)
        number = int(number_match.group(1)) if number_match else None
        method_url_match = re.search(r'\[(POST|GET|PUT|DELETE|PATCH)\]\s([^\n]+)', chunk)
        method = method_url_match.group(1) if method_url_match else None
        url = method_url_match.group(2) if method_url_match else None
        uniq_match = re.search(r'-> Uniqueness Reason:\s(.+)', chunk)
        uniqueness_reason = uniq_match.group(1) if uniq_match else None

        # --- Payload key/value extraction ---
        payload_ids = dict(re.findall(r"- Payload Key:\s*'([^']+)'\s*=\s*'([^']+)'", chunk))

        # --- Header key/value extraction ---
        header_ids = dict(re.findall(r"- Header Name \(for key '([^']+)'\):\s*'([^']+)'", chunk))

        # --- URL Query IDs extraction ---
        url_ids = {}
        if url:
            parsed = urlparse(url)
            query_params = parse_qs(parsed.query)
            for key, values in query_params.items():
                for value in values:
                    if (
                        "id" in key.lower()
                        or "uid" in key.lower()
                        or "session" in key.lower()
                        or "token" in key.lower()
                        or re.search(r'\b[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}\b', value, re.I)
                        or re.search(r'\d{10,}', value)
                    ):
                        url_ids[key] = value

        # --- Combine all correlation IDs ---
        correlation_dict = {**payload_ids, **header_ids, **url_ids}

        requests.append({
            'number': number,
            'method': method,
            'url': url,
            'uniqueness_reason': uniqueness_reason,
            'correlation_dict': correlation_dict
        })

    return requests


# --- MAIN EXECUTION ---
file_path = 'sample.txt'
requests_list = read_requests_from_file(file_path)

# Collect all correlation keys globally
mydict = defaultdict(set)

for req in requests_list:
    print(f"\nRequest {req['number']}: {req['method']} {req['url']}")
    print(f"  Uniqueness Reason: {req['uniqueness_reason']}")
    print(f"  Extracted Correlation Dictionary:")
    if req['correlation_dict']:
        for k, v in req['correlation_dict'].items():
            mydict[k].add(v)
            print(f"    {k}: {v}")
    else:
        print("    (No correlation keys found)")
    print('-' * 120)

# --- Final Global Correlation Dictionary ---
print("\n\n=== 🔍 CONSOLIDATED CORRELATION MAP (All Requests) ===")
for key, values in mydict.items():
    print(f"\n{key}:")
    for val in values:
        print(f"   ↳ {val}")

# Optional: Save as JSON
with open("correlation_map.json", "w", encoding="utf-8") as f:
    json.dump({k: list(v) for k, v in mydict.items()}, f, indent=4)
print("\n✅ correlation_map.json saved.")

import json
from typing import Optional, Tuple, Dict, Any
from collections import defaultdict

# --- Configuration ---
HAR_FILE_NAME = "network_log.har"

# Example key-value correlation dictionary (fill yours dynamically)
key_val_dict = mydict
# --- Core Function ---

def find_producer_consumer(har_file_path: str, target_id: str) -> Tuple[Optional[dict], Optional[dict]]:
    """
    Finds the first producer and consumer request for a given unique ID in a HAR file.
    The producer is defined as the first request whose response contains the ID.
    The consumer is the first request where the request itself contains the ID.
    """
    try:
        with open(har_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading {har_file_path}: {e}")
        return None, None

    entries = data.get('log', {}).get('entries', [])
    producer_entry, consumer_entry = None, None

    for i, entry in enumerate(entries):
        response_data = json.dumps(entry.get('response', {}))
        if target_id in response_data:
            producer_entry = {
                'number': i + 1,
                'method': entry['request']['method'],
                'url': entry['request']['url'],
                'role': 'Producer (Response)',
                'location': 'Response Body/Headers'
            }
            break

    for i, entry in enumerate(entries):
        request_data = json.dumps(entry.get('request', {}))
        if target_id in request_data:
            consumer_entry = {
                'number': i + 1,
                'method': entry['request']['method'],
                'url': entry['request']['url'],
                'role': 'Consumer (Request)',
                'location': 'Request URL/Headers/Payload'
            }
            break

    return producer_entry, consumer_entry


# --- Loop through all keys and values ---

print(f"\n=== 🔍 CORRELATION TRACE MAP from {HAR_FILE_NAME} ===\n")

for key, values in key_val_dict.items():
    print(f"\n🧩 Key: {key}")
    for val in values:
        print(f"   ↳ Checking Value: {val}")
        producer, consumer = find_producer_consumer(HAR_FILE_NAME, val)

        if producer:
            print(f"      ✅ PRODUCER: #{producer['number']} → {producer['method']} {producer['url']}")
        else:
            print(f"      ⚠️ No server-side producer found (client-generated or static).")

        if consumer:
            print(f"      ⭐ CONSUMER: #{consumer['number']} → {consumer['method']} {consumer['url']}")
        else:
            print(f"      ❌ Consumer not found in HAR (not used).")

    print("-" * 100)
#
# import os
# import json
# from dotenv import load_dotenv
#
# from agno.agent import Agent as AgnoAgent
# from agno.models.azure import AzureOpenAI
#
# load_dotenv()
# AZURE_OPENAI_KEY = os.getenv('AZURE_OPENAI_KEY')
# AZURE_OPENAI_ENDPOINT = os.getenv('AZURE_OPENAI_ENDPOINT')
#
# def get_agno_agent():
#     instructions = """
#     You are a correlation assistant for load testing automation.
#
#     Given:
#       1. A HAR response (JSON or HTML) that contains a dynamic ID.
#       2. A target value to extract (the actual ID string).
#
#     Task:
#       - Generate a **K6 correlation snippet** in JavaScript.
#       - Use realistic extraction methods like:
#           - JSON.parse() and `response.json()` for API responses.
#           - Regex (using `response.body.match()`) for text responses.
#           - DOM parsing (`parseHTML()`) for HTML responses.
#       - Store the extracted value in a variable like:
#           ```js
#           let session_id = response.json().session_id;
#           ```
#         or
#           ```js
#           let token = response.body.match(/"token":"(.*?)"/)[1];
#           ```
#       - Always return **clean, ready-to-use K6 code** only (no explanation).
#     """
#     return AgnoAgent(
#         model=AzureOpenAI(
#             azure_endpoint=AZURE_OPENAI_ENDPOINT,
#             api_key=AZURE_OPENAI_KEY,
#             id='gpt-4o',
#             api_version='2024-08-01-preview'
#         ),
#         markdown=False,
#         instructions=instructions
#     )
#
# # --- HAR Lookup Function ---
# def find_producer_consumer(har_file_path: str, target_id: str) -> Tuple[Optional[dict], Optional[dict]]:
#     with open(har_file_path, 'r', encoding='utf-8') as f:
#         data = json.load(f)
#
#     entries = data.get('log', {}).get('entries', [])
#     producer_entry, consumer_entry = None, None
#
#     for i, entry in enumerate(entries):
#         if target_id in json.dumps(entry.get('response', {})):
#             producer_entry = {
#                 'number': i + 1,
#                 'entry': entry,
#                 'method': entry['request']['method'],
#                 'url': entry['request']['url']
#             }
#             break
#
#     for i, entry in enumerate(entries):
#         if target_id in json.dumps(entry.get('request', {})):
#             consumer_entry = {
#                 'number': i + 1,
#                 'entry': entry,
#                 'method': entry['request']['method'],
#                 'url': entry['request']['url']
#             }
#             break
#
#     return producer_entry, consumer_entry
#
#
# # --- Execution ---
# agno_agent = get_agno_agent()
# print(f"\n=== ⚙️  K6 Correlation Extraction Map for {HAR_FILE_NAME} ===\n")
#
# for key, values in key_val_dict.items():
#     print(f"\n🧩 Key: {key}")
#     for val in values:
#         print(f"   ↳ Checking Value: {val}")
#         producer, consumer = find_producer_consumer(HAR_FILE_NAME, val)
#
#         if producer:
#             print(f"      ✅ PRODUCER FOUND → #{producer['number']} ({producer['method']} {producer['url']})")
#             response_text = json.dumps(producer['entry'].get('response', {}))
#
#             # Send HAR response + target to AGNO Agent
#             prompt = f"""
#             Response Body/Headers:
#             {response_text}
#
#             Target Value to extract: {val}
#
#             Generate K6 code snippet to extract this value dynamically.
#             """
#             k6_snippet = agno_agent.run(prompt)
#             print("------ K6 Extraction Rule ------")
#             print(k6_snippet)
#             print("-------------------------------")
#
#         else:
#             print(f"      ⚠️ No producer found (ID may be client-generated).")
#
#         if consumer:
#             print(f"      ⭐ CONSUMER FOUND → #{consumer['number']} ({consumer['method']} {consumer['url']})")
#         else:
#             print(f"      ❌ Consumer not found in HAR.")
#
#     print("=" * 110)
import os
import json
import re
from typing import Tuple, Optional
from dotenv import load_dotenv

from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI

# -------------------------------------------------
# Load environment variables
# -------------------------------------------------
load_dotenv()
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")

# -------------------------------------------------
# Configurable paths
# -------------------------------------------------
HAR_FILE_NAME = "network_log.har"
CORRELATION_MAP_FILE = "correlation_map.json"
K6_SCRIPT_FILE = "k6_script_all_har1_requests.js"
OUTPUT_FILE = "k6_script_all_har1_requests_correlated.js"

# -------------------------------------------------
# AGNO Agent Setup
# -------------------------------------------------
def get_agno_agent():
    instructions = """
    You are a correlation assistant for load testing automation.

    Task:
      - Given a HAR response (JSON, HTML, or text) and a target ID value,
        generate a ready-to-use K6 correlation snippet that extracts this value dynamically.
      - Use realistic extraction methods:
          response.json().field
          response.body.match(/"token":"(.*?)"/)[1]
          parseHTML(response.body).find('input[name="csrf"]').attr('value')
      - Assign to a variable named based on the key (like session_id, token_id).
      - Output only the pure JavaScript K6 code, no markdown or explanations.
    """
    return AgnoAgent(
        model=AzureOpenAI(
            azure_endpoint=AZURE_OPENAI_ENDPOINT,
            api_key=AZURE_OPENAI_KEY,
            id="gpt-4o",
            api_version="2024-08-01-preview"
        ),
        markdown=False,
        instructions=instructions
    )

# -------------------------------------------------
# Find producer & consumer in HAR
# -------------------------------------------------
def find_producer_consumer(har_file_path: str, target_id: str) -> Tuple[Optional[dict], Optional[dict]]:
    with open(har_file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    entries = data.get("log", {}).get("entries", [])
    producer_entry, consumer_entry = None, None

    # Find producer (response contains the target_id)
    for i, entry in enumerate(entries):
        if target_id in json.dumps(entry.get("response", {})):
            producer_entry = {
                "number": i + 1,
                "entry": entry,
                "method": entry["request"]["method"],
                "url": entry["request"]["url"]
            }
            break

    # Find consumer (request contains the target_id)
    for i, entry in enumerate(entries):
        if target_id in json.dumps(entry.get("request", {})):
            consumer_entry = {
                "number": i + 1,
                "entry": entry,
                "method": entry["request"]["method"],
                "url": entry["request"]["url"]
            }
            break

    return producer_entry, consumer_entry

# -------------------------------------------------
# Main correlation logic
# -------------------------------------------------
def correlate_script():
    agno_agent = get_agno_agent()

    # Load correlation map
    with open(CORRELATION_MAP_FILE, "r", encoding="utf-8") as f:
        key_val_dict = json.load(f)

    # Load existing JS script
    with open(K6_SCRIPT_FILE, "r", encoding="utf-8") as f:
        js_code = f.read()

    print(f"\n=== ⚙️  Starting Correlation for {HAR_FILE_NAME} ===\n")

    correlation_inserts = []

    for key, values in key_val_dict.items():
        print(f"\n🧩 Key: {key}")
        for val in values:
            print(f"   ↳ Checking Value: {val}")
            producer, consumer = find_producer_consumer(HAR_FILE_NAME, val)

            if producer:
                print(f"      ✅ PRODUCER: #{producer['number']} → {producer['method']} {producer['url']}")
            else:
                print(f"      ⚠️ Producer not found — likely client-generated.")
                continue

            if consumer:
                print(f"      ⭐ CONSUMER: #{consumer['number']} → {consumer['method']} {consumer['url']}")
            else:
                print(f"      ❌ Consumer not found in HAR.")

            # Generate snippet using AGNO Agent
            response_text = json.dumps(producer["entry"].get("response", {}))
            prompt = f"""
            Response Body or Headers:
            {response_text}

            Target Value: {val}

            Generate JS snippet to extract this dynamically in K6.
            """
            try:
                result = agno_agent.run(prompt)
                snippet = getattr(result, "content", result)
                if not isinstance(snippet, str):
                    snippet = str(snippet)
                snippet = snippet.strip()

                variable_name = key.replace("-", "_").replace(" ", "_")
                print(f"      ✅ Generated snippet for {variable_name}")

                # Insert snippet AFTER producer request (where ID is produced)
                insert_position = len(js_code)
                producer_url = producer["url"]
                match = re.search(re.escape(producer_url), js_code)
                if match:
                    insert_position = match.end()
                    print(f"      ✳️ Inserting extraction after response of {producer_url}")

                correlation_inserts.append((insert_position, f"\n// Extract {variable_name}\n{snippet}\n"))

                # Replace static ID with variable in consumer requests
                js_code = re.sub(re.escape(val), f"${{{variable_name}}}", js_code)

            except Exception as e:
                print(f"⚠️  Error generating snippet for {val}: {e}")

    # Inject correlation snippets in reverse order (safe insertion)
    for pos, snippet in sorted(correlation_inserts, key=lambda x: x[0], reverse=True):
        js_code = js_code[:pos] + snippet + js_code[pos:]

    # Save updated JS script
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(js_code)

    print(f"\n✅ Correlation completed successfully!")
    print(f"   → Updated K6 script saved as: {OUTPUT_FILE}")

# -------------------------------------------------
# Run
# -------------------------------------------------
if __name__ == "__main__":
    correlate_script()
