import json, re,os
from textwrap import dedent
from typing import Dict, Any, List, Tuple
from dotenv import load_dotenv
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI


# Load environment variables for Azure OpenAI keys
load_dotenv()
azure_openai_api_key_gpt4 = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint_gpt4 = os.getenv('AZURE_OPENAI_ENDPOINT')


# --- HAR FILES ---
HAR_FILE_1 = "network_log.har"
HAR_FILE_2 = "network_log1.har"
K6_FILE_OUTPUT = "k6_script_correlated.js"

# --- Ignore list ---
IGNORED_PATTERNS = [
    r"google\.com", r"bing\.com", r"twitter\.com", r"facebook\.com",
    r"reddit\.com", r"linkedin\.com", r"google-analytics.com", r"googletagmanager.com",
    r"\.css", r"\.png", r"\.jpg", r"\.gif", r"\.ico", r"\.woff2", r"\.svg"
]
IGNORED_REGEX = re.compile("|".join(IGNORED_PATTERNS), re.IGNORECASE)




agno_gen_agent = AgnoAgent(
    model=AzureOpenAI(
        azure_endpoint=azure_openai_endpoint_gpt4,
        api_key=azure_openai_api_key_gpt4,
        id='gpt-4o',
        api_version='2024-08-01-preview'
    ),
    markdown=True,
    instructions=dedent("""
    Core Task:
    - Scan the response body + headers of a request.
    - Identify if it contains dynamic values like tokens, IDs, session keys.
    - Suggest exact extraction logic usable in k6:
      * res.json().field
      * res.body.match(/regex/)
      * res.headers["header-name"]
    - Suggest which later requests should reuse them.
    """).strip(),
)


def normalize_headers(headers: List[Dict[str, str]]) -> Dict[str, str]:
    normalized = {}
    for header in headers:
        name = header.get('name', '').lower()
        value = header.get('value', '')
        if name and name not in ['cookie', 'host', ':authority', 'content-length', 'connection']:
            normalized[name] = value
    return normalized


def extract_requests(file_path: str) -> List[Dict[str, Any]]:
    """Extract GET/POST requests from HAR"""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    requests = []
    for entry in data.get("log", {}).get("entries", []):
        req = entry.get("request", {})
        res = entry.get("response", {})

        method = req.get("method", "")
        url = req.get("url", "")
        if method not in ["GET", "POST"]: 
            continue
        if IGNORED_REGEX.search(url):
            continue

        headers = normalize_headers(req.get("headers", []))
        payload = None
        postData = req.get("postData", {})
        if method == "POST" and postData:
            text_data = postData.get("text", "")
            if "application/json" in postData.get("mimeType", "") and text_data:
                try:
                    payload = json.loads(text_data)
                except:
                    payload = text_data
            elif text_data:
                payload = text_data

        requests.append({
            "url": url,
            "method": method,
            "headers": headers,
            "payload": payload,
            "response": {
                "status": res.get("status"),
                "headers": res.get("headers", []),
                "content": res.get("content", {}).get("text", "")
            }
        })

    return requests


def analyse_with_agent(req: Dict[str, Any]):
    """Send request+response to agent to detect correlation candidates"""
    response_text = req["response"]["content"] or ""
    headers = {h["name"]: h["value"] for h in req["response"]["headers"]}
    query = f"""
    URL: {req['url']}
    Method: {req['method']}
    Response Status: {req['response']['status']}
    Response Headers: {json.dumps(headers)}
    Response Body (truncated): {response_text[:500]}
    """

    result = agno_gen_agent.run(query)
    return str(result.content)


def create_k6_script(requests: List[Dict[str, Any]], filename: str):
    script = [
        "import http from 'k6/http';",
        "import { check, group, sleep } from 'k6';",
        "",
        "export const options = {",
        "  stages: [",
        "    { duration: '30s', target: 10 },",
        "    { duration: '1m', target: 10 },",
        "    { duration: '30s', target: 0 },",
        "  ],",
        "  thresholds: {",
        "    http_req_failed: ['rate<0.01'],",
        "    http_req_duration: ['p(95)<500'],",
        "  },",
        "};",
        "",
        "export default function () {",
    ]

    for i, req in enumerate(requests, 1):
        url = req["url"]
        method = req["method"]

        script.append(f"  // Request {i}: {method} {url}")
        headers_js = json.dumps(req["headers"])
        params = f"{{ headers: {headers_js} }}"

        if method == "GET":
            script.append(f"  let res{i} = http.get('{url}', {params});")
        else:
            payload = json.dumps(req["payload"]) if req["payload"] else "null"
            script.append(f"  let res{i} = http.post('{url}', {payload}, {params});")

        script.append(f"  check(res{i}, {{ 'status is 200': (r) => r.status === 200 }});")
        script.append("  sleep(1);")

        # --- call agent for correlation hints ---
        hints = analyse_with_agent(req)
        script.append(f"  // Agent correlation hint: {hints}")

    script.append("}")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(script))
    print(f"[+] K6 correlated script written to {filename}")


if __name__ == "__main__":
    reqs = extract_requests(HAR_FILE_1)
    create_k6_script(reqs, K6_FILE_OUTPUT)
