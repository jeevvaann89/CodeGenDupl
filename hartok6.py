import json, re, os
from dotenv import load_dotenv
import sys
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI
from textwrap import dedent

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()


azure_openai_api_key_gpt35 = os.getenv('AZURE_OPENAI_KEY_gpt35')
azure_openai_endpoint_gpt35 = os.getenv('AZURE_OPENAI_ENDPOINT_gpt35')


# Load HAR file
with open('network_log.har', 'r', encoding="utf-8") as f:
    har_data = json.load(f)

requests = har_data['log']['entries']
k6_requests = []

# Patterns to exclude (3rd party + CDNs)
EXCLUDE_PATTERNS = [
    r'google\.com', r'googleapis\.com', r'fonts\.gstatic', r'analytics', r'googletagmanager\.com', r'patchright-init-script-inject.internal',
    r'facebook\.com', r'twitter\.com', r'cdn', r'doubleclick'
]

# File extensions to skip (images, icons)
IMAGE_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.webp')

def is_excluded(url):
    if any(re.search(pattern, url) for pattern in EXCLUDE_PATTERNS):
        return True
    if url.lower().endswith(IMAGE_EXTENSIONS):
        return True
    return False

for req in requests:
    url = req['request']['url']
    method = req['request']['method']

    if is_excluded(url):
        continue  # skip unwanted requests

    # Extract headers if available
    headers = {h['name']: h['value'] for h in req['request']['headers']}
    headers_json = f", {{ headers: {json.dumps(headers)} }}" if headers else ""

    # Build K6 request
    k6_line = f"  let res = http.{method.lower()}('{url}'{headers_json});\n"
    k6_line += f"  check(res, {{ 'status is 200': (r) => r.status === 200 }});\n"
    k6_requests.append(k6_line)

# Assemble final K6 script
k6_script = """import http from 'k6/http';
import { check } from 'k6';

export default function() {
"""
k6_script += "".join(k6_requests)
k6_script += "}\n"

# Save to file
with open('script.js', 'w') as f:
    f.write(k6_script)

print("✅ K6 script generated: script.js")




# agno_gen_agent = AgnoAgent(
#     model=AzureOpenAI(
#         api_key=azure_openai_api_key_gpt35,
#         azure_endpoint=azure_openai_endpoint_gpt35,
#         id='gpt-35-turbo',
#         api_version='2024-12-01-preview',
#     ),
#     markdown=True,
#     instructions=dedent("""
#     You are an expert k6 developer.
#     Take the provided raw k6 script (script.js with http.get/post calls).
#     Transform it into a **complete load testing script** with:
#     - `options` including stages (ramp-up, steady load, ramp-down) and thresholds
#     - `sleep()` calls to simulate user think-time
#     - `check()` calls with descriptive messages
#     - Authentication handling (extract token from login responses if available)
#     - Clear step comments (homepage, login, user actions, etc.)
#
#     Skip image or static asset requests (.png, .jpg, .gif, .svg, .ico, .webp).
#     Only keep meaningful API and page requests.
#     """).strip(),
#     expected_output=dedent("""
#     javascript
#     import http from 'k6/http';
#     import { check, sleep } from 'k6';
#
#     export const options = {
#       stages: [
#         { duration: '30s', target: 20 },
#         { duration: '1m', target: 20 },
#         { duration: '30s', target: 0 },
#       ],
#       thresholds: {
#         'http_req_duration': ['p(95)<500'],
#         'http_req_failed': ['rate<0.01'],
#       },
#     };
#
#     export default function () {
#       // Example user flow
#       let res = http.get('http://your-app.com/');
#       check(res, { 'homepage loaded successfully': (r) => r.status === 200 });
#       sleep(1);
#     }
#     """).strip(),
# )
#
# # ✅ Read the raw script.js (input)
# with open("script.js", "r") as f:
#     raw_script = f.read()
#
# # ✅ Run agent on the script.js contents
# # Use the correct attribute for the content string
# response = agno_gen_agent.run(raw_script)
# # 🔑 Change 1: Get the content string directly from the response object
# output_text = response.content
#
# # Your existing cleanup logic (which is correct for stripping Markdown fences)
# if output_text.startswith("```"):
#     # Split by the first newline to remove the starting ```javascript
#     output_text = output_text.split("\n", 1)[1]
#
#     # Remove the trailing ```
#     if output_text.strip().endswith("```"):
#         output_text = "\n".join(output_text.split("\n")[:-1])
#
# # Save the generated K6 script
# with open("final_k6_script.js", "w", encoding="utf-8") as f:
#     f.write(output_text)
#
# print("✅ Final structured K6 script generated: final_k6_script.js")
#
# ==========================================================================================================================
agno_gen_agent = AgnoAgent(
      model=AzureOpenAI(
        azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
        api_key=os.getenv('AZURE_OPENAI_KEY'),
        id='gpt-4o',
        api_version='2024-08-01-preview'),
      markdown=True,
      instructions=dedent("""
   Core Task:
Transform the raw script into a single, complete, production-ready k6 script (script.js) 
directly from the HAR file data provided below. 
Do NOT invent or assume requests. Only use the requests that actually appear in the HAR.

Script Requirements:

1. Requests:
   - Include every meaningful request from the HAR in the correct chronological order.
   - Do NOT add login/auth flows if they are not present in the HAR.
   - Exclude static assets (images, fonts, CSS, JavaScript, .ico) unless they are API/XHR or user-triggered requests.

2. Options & Load Profile:
   - Add a robust options block with 3-stage ramp-up, steady load, and ramp-down.
   - Define thresholds:
     * http_req_failed < 1%
     * http_req_duration{p95} < 500ms

3. Grouping:
   - Use group() to structure the flow logically based on HAR navigation steps 
     (e.g., "Homepage", "Search", "API Calls").
   - Preserve the same order as in the HAR.

4. Correlation Logic:
   - If HAR shows dynamic values (tokens, IDs, session keys, query params, hidden fields), 
     extract them using valid k6 methods (res.json(), res.body with RegExp, or res.html().find()).
   - Reuse these extracted values in subsequent requests.
   - Do NOT use non-existent APIs like `.extract()`.

5. Validation & Checks:
   - Add check() for every request to verify:
     * status === 200 (or the actual expected code if different in HAR)
     * a meaningful response element (JSON key or HTML element).
   - Include descriptive messages in each check.

6. Think Time:
   - Insert sleep(1–5) between requests to simulate user think-time.

7. Code Quality:
   - Use let or const for variables.
   - Add comments explaining:
     * purpose of each request
     * correlation logic
     * why a check is performed.

Input Provided:
- The raw HAR requests (parsed for you).
- Any extracted correlation candidates.

Output:
- A single valid JavaScript file (script.js).
- No Markdown fences, no extra commentary.
- The script must exactly reflect the HAR requests in sequence.
    """).strip(),
    expected_output=dedent("""
    javascript
    import http from 'k6/http';
    import { check, sleep } from 'k6';

    export const options = {
      stages: [
        { duration: '30s', target: 20 },
        { duration: '1m', target: 20 },
        { duration: '30s', target: 0 },
      ],
      thresholds: {
        'http_req_duration': ['p(95)<500'],
        'http_req_failed': ['rate<0.01'],
      },
    };

    export default function () {
      // Example user flow
      let res = http.get('http://your-app.com/');
      check(res, { 'homepage loaded successfully': (r) => r.status === 200 });
      sleep(1);

      // Extract token from response
      let token = res.json().token;
      // Use the extracted token in the subsequent request
      res = http.get('http://your-app.com/api/data', {
        headers: { Authorization: `Bearer ${token}` },
      });
      check(res, { 'data loaded successfully': (r) => r.status === 200 });
      sleep(1);
    }
    """).strip(),
)

# Read the raw script.js (input)
with open("script.js", "r") as f:
    raw_script = f.read()

import ijson
import logging
import re

logging.basicConfig(level=logging.INFO)


def process_har_entries(file_path):
    unique_elements = {}
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # Stream through the entries array in the HAR log
            entries = ijson.items(f, 'log.entries.item')
            for entry in entries:
                request = entry.get('request')
                response = entry.get('response')
                if request and response:
                    # Process request and response here
                    print("Request URL:", request.get('url'))
                    print("Response status:", response.get('status'))
                    print()
                    # Identify unique elements in the response
                    # For example, let's assume we're looking for tokens
                    if 'text' in response['content']:
                        token_match = re.search(r'token=([a-zA-Z0-9]+)', response['content']['text'])
                        if token_match:
                            token = token_match.group(1)
                            unique_elements[request['url']] = token
                else:
                    logging.warning("Missing request or response data")
    except Exception as e:
        logging.error(f"An error occurred: {e}")
    return unique_elements


# Usage
unique_elements = process_har_entries('network_log.har')

# Run agent on the script.js contents
response = agno_gen_agent.run(raw_script)

# Get the content string directly from the response object
output_text = response.content

# Add correlation logic to the output script
for url, token in unique_elements.items():
    output_text = output_text.replace(f'http.get("{url}"', f'http.get("{url}"\n .extract({{"token": "{token}"}})')

# Your existing cleanup logic (which is correct for stripping Markdown fences)
if output_text.startswith(""):
    # Split by the first newline to remove the starting javascript
    output_text = output_text.split("\n", 1)[1]
    # Remove the trailing
    if output_text.strip().endswith(""):
        output_text = "\n".join(output_text.split("\n")[:-1])

# Save the generated K6 script
with open("final_k6_script.js", "w", encoding="utf-8") as f:
    f.write(output_text)

print("✅ Final structured K6 script generated: final_k6_script.js")

# ==============================================================================================
