import http from 'k6/http';
import { check, group, sleep } from 'k6';

// --- K6 OPTIONS & THRESHOLDS ---
export const options = { /* ... */ };

// --- GLOBAL CORRELATION VARIABLES (Simulated) ---
let SESSION_ID = '';

// --- MAIN DEFAULT FUNCTION ---
export default function () {
  group('User Workflow Steps (Common to Both HARs)', function () {

    // Request #1: GET https://acdn.mercury.com/next-integrations/integrations/vend...
    let url1 = `https://acdn.mercury.com/next-integrations/integrations/vendor/commons.a61d7bea37d2de5d4b69.js.gz`;
    let params1 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res1 = http.get(url1, params1);
    check(res1, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #2: GET https://ldr.mercury.com/sdk/goals/66159a6a3964210fbe4f0070...
    let url2 = `https://ldr.mercury.com/sdk/goals/66159a6a3964210fbe4f0070`;
    let params2 = { headers: {
            "accept": "*/*",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "x-launchdarkly-user-agent": "JSClient/3.5.0",
            "x-launchdarkly-wrapper": "react-client-sdk/3.6.0",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res2 = http.get(url2, params2);
    check(res2, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #3: GET https://getrockerbox.com/jpuid?jsonp=RB.jsonPUID...
    let url3 = `https://getrockerbox.com/jpuid?jsonp=RB.jsonPUID`;
    let params3 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res3 = http.get(url3, params3);
    check(res3, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #4: GET https://ldr.mercury.com/sdk/evalx/66159a6a3964210fbe4f0070/c...
    let url4 = `https://ldr.mercury.com/sdk/evalx/66159a6a3964210fbe4f0070/contexts/eyJraW5kIjoibXVsdGkiLCJvcmciOnsiY2FsbHNpZ24iOiJtZXJjdXJ5LWRlbW8iLCJrZXkiOiI1Njc4Iiwib3JnYW5pemF0aW9uS2luZCI6ImJ1c2luZXNzIiwibmFtZSI6Ik1lcmN1cnkgRGVtbyJ9LCJ1c2VyIjp7ImtleSI6InRlYW0taWQtMCIsImlkIjoidGVhbS1pZC0wIiwidXNlck9yZ0lkIjoib3JnLXVzZXItaWQtMCIsImVtYWlsIjoiamFuZUBkZW1vLm1lcmN1cnkuY29tIiwiY2FsbHNpZ24iOiJtZXJjdXJ5LWRlbW8iLCJyb2xlIjoiYWRtaW5pc3RyYXRvciJ9LCJvcmdVc2VyIjp7ImtleSI6Im9yZy11c2VyLWlkLTAiLCJyb2xlIjoiYWRtaW5pc3RyYXRvciIsImVtYWlsIjoiamFuZUBkZW1vLm1lcmN1cnkuY29tIiwiY2FsbHNpZ24iOiJtZXJjdXJ5LWRlbW8ifSwiZGV2aWNlIjp7ImtleSI6IjIwY2E0MTE3LWU4NjEtMzg5My1hNmJkLTY4NDQwYzliZWM0MCIsImJyb3dzZXJOYW1lIjoiQ2hyb21lIiwiYnJvd3NlclZlcnNpb24iOiIxMzYuMC4wLjAiLCJvc05hbWUiOiJXaW5kb3dzIiwib3NWZXJzaW9uIjoiMTAifX0`;
    let params4 = { headers: {
            "accept": "*/*",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "x-launchdarkly-user-agent": "JSClient/3.5.0",
            "x-launchdarkly-wrapper": "react-client-sdk/3.6.0",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res4 = http.get(url4, params4);
    check(res4, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #5: GET https://psb.taboola.com/topics_api...
    let url5 = `https://psb.taboola.com/topics_api`;
    let params5 = { headers: {
            "accept": "*/*",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "sec-browsing-topics": "();p=P0000000000000000000000000000000",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res5 = http.get(url5, params5);
    check(res5, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #6: GET https://acdn.mercury.com/v1/projects/GH5pEFkoRDgA3WeDpHMdUk1...
    let url6 = `https://acdn.mercury.com/v1/projects/GH5pEFkoRDgA3WeDpHMdUk1GIxJwrKh5/settings`;
    let params6 = { headers: {
            "accept": "*/*",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res6 = http.get(url6, params6);
    check(res6, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #7: GET https://js.stripe.com/v3/fingerprinted/js/m-outer-15a2b40a05...
    let url7 = `https://js.stripe.com/v3/fingerprinted/js/m-outer-15a2b40a058ddff1cffdb63779fe3de1.js`;
    let params7 = { headers: {
            "accept": "*/*",
            "referer": "https://js.stripe.com/v3/m-outer-3437aaddcdf6922d623e172c2d6f9278.html",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res7 = http.get(url7, params7);
    check(res7, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #8: GET https://acdn.mercury.com/next-integrations/integrations/face...
    let url8 = `https://acdn.mercury.com/next-integrations/integrations/facebook-pixel/2.11.5/facebook-pixel.dynamic.js.gz`;
    let params8 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res8 = http.get(url8, params8);
    check(res8, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #9: GET https://acdn.mercury.com/next-integrations/actions/google-an...
    let url9 = `https://acdn.mercury.com/next-integrations/actions/google-analytics-4-web/2f6b904b492c90e22115.js`;
    let params9 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res9 = http.get(url9, params9);
    check(res9, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #10: POST https://aapi.mercury.com/v1/m...
    let url10 = `https://aapi.mercury.com/v1/m`;
    let params10 = { headers: {
            "accept": "*/*",
            "content-type": "text/plain",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let payload10 = "{\"series\":[{\"type\":\"Counter\",\"metric\":\"analytics_js.integration.invoke\",\"value\":1,\"tags\":{\"method\":\"load\",\"integration_name\":\"Google Analytics 4 Web customEvent\",\"type\":\"action\",\"library\":\"analytics.js\",\"library_version\":\"npm:next-1.73.0\"}},{\"type\":\"Counter\",\"metric\":\"analytics_js.integration.invoke\",\"value\":1,\"tags\":{\"method\":\"page\",\"integration_name\":\"Visual Tagger\",\"type\":\"classic\",\"library\":\"analytics.js\",\"library_version\":\"npm:next-1.73.0\"}},{\"type\":\"Counter\",\"metric\":\"analytics_js.integration.invoke\",\"value\":1,\"tags\":{\"method\":\"page\",\"integration_name\":\"Google Analytics 4 Web setConfigurationFields\",\"type\":\"action\",\"library\":\"analytics.js\",\"library_version\":\"npm:next-1.73.0\"}}]}";
    let res10 = http.post(url10, payload10, params10);
    check(res10, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #11: GET https://r2kt3s7m.mercury.com/integrations?source=mercury...
    let url11 = `https://r2kt3s7m.mercury.com/integrations?source=mercury`;
    let params11 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res11 = http.get(url11, params11);
    check(res11, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #12: GET https://r2kt3s7m.mercury.com/assets/wxyz.rb.js...
    let url12 = `https://r2kt3s7m.mercury.com/assets/wxyz.rb.js`;
    let params12 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res12 = http.get(url12, params12);
    check(res12, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #13: GET https://patchright-init-script-inject.internal/...
    let url13 = `https://patchright-init-script-inject.internal/`;
    let params13 = { headers: {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "referer": "https://js.stripe.com/",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res13 = http.get(url13, params13);
    check(res13, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #14: POST https://aapi.mercury.com/v1/t...
    let url14 = `https://aapi.mercury.com/v1/t`;
    let params14 = { headers: {
            "accept": "*/*",
            "content-type": "text/plain",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let payload14 = "{\"timestamp\":\"2025-10-09T12:29:11.128Z\",\"integrations\":{\"Actions Amplitude\":{\"session_id\":1760012949457}},\"event\":\"session-replay-start\",\"type\":\"track\",\"properties\":{\"environment\":\"demo\",\"path\":\"/accounts/credit\",\"url\":\"https://demo.mercury.com/accounts/credit\",\"gitSha\":\"107f558846c1f9dfbc002ba22e35fff0262b501f\",\"gitCommitDate\":\"2025-10-09T10:54:44.000Z\",\"[Amplitude] Session Replay ID\":\"d18e1284-0c53-4d23-a713-5b3b00986ae3/1760012949457\"},\"context\":{\"page\":{\"path\":\"/accounts/credit\",\"referrer\":\"\",\"search\":\"\",\"title\":\"Mercury | Banking for Startups\",\"url\":\"https://demo.mercury.com/accounts/credit\"},\"userAgent\":\"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36\",\"userAgentData\":{\"brands\":[{\"brand\":\"Not.A/Brand\",\"version\":\"99\"},{\"brand\":\"Chromium\",\"version\":\"136\"}],\"mobile\":false,\"platform\":\"Windows\"},\"locale\":\"en-US\",\"library\":{\"name\":\"analytics.js\",\"version\":\"npm:next-1.73.0\"},\"timezone\":\"UTC\"},\"messageId\":\"ajs-next-1760012951128-bd232713-5b3b-4098-aae3-705bc7e87579\",\"anonymousId\":\"d18e1284-0c53-4d23-a713-5b3b00986ae3\",\"writeKey\":\"GH5pEFkoRDgA3WeDpHMdUk1GIxJwrKh5\",\"userId\":null,\"sentAt\":\"2025-10-09T12:29:11.177Z\",\"_metadata\":{\"bundled\":[\"Bing Ads\",\"Facebook Pixel\",\"Google AdWords New\",\"Google Tag Manager\",\"Hindsight\",\"Segment.io\",\"Visual Tagger\"],\"unbundled\":[\"Amplitude\",\"Customer.io\",\"Google Analytics\",\"Marketo V2\"],\"bundledIds\":[\"6418bede9da2f9f1d824a15c\",\"5d92e0e599ef4f454d509b0d\",\"620fe2368d00ae52ee1a26a1\",\"63cf2e334c15be7ba51371c5\",\"653fc53af0eda49016c4e5d1\",\"5d886e352b89bf30bfb66e0c\"]}}";
    let res14 = http.post(url14, payload14, params14);
    check(res14, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #15: GET https://cdn.taboola.com/libtrc/unip/1662286/tfa.js...
    let url15 = `https://cdn.taboola.com/libtrc/unip/1662286/tfa.js`;
    let params15 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res15 = http.get(url15, params15);
    check(res15, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #16: GET https://acdn.mercury.com/next-integrations/integrations/bing...
    let url16 = `https://acdn.mercury.com/next-integrations/integrations/bing-ads/2.0.3/bing-ads.dynamic.js.gz`;
    let params16 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res16 = http.get(url16, params16);
    check(res16, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #17: GET https://acdn.mercury.com/next-integrations/integrations/vend...
    let url17 = `https://acdn.mercury.com/next-integrations/integrations/vendor/commons.59560acdd69ed701c941.js.gz`;
    let params17 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res17 = http.get(url17, params17);
    check(res17, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #18: GET https://acdn.mercury.com/next-integrations/actions/845/b7199...
    let url18 = `https://acdn.mercury.com/next-integrations/actions/845/b71991e64b93843f6eeb.js`;
    let params18 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res18 = http.get(url18, params18);
    check(res18, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #19: GET https://cdn.taboola.com/scripts/eid-ls-new.es5.js...
    let url19 = `https://cdn.taboola.com/scripts/eid-ls-new.es5.js`;
    let params19 = { headers: {
            "referer": "https://demo.mercury.com/"
        } };
    let res19 = http.get(url19, params19);
    check(res19, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #20: GET https://sr-client-cfg.amplitude.com/config?api_key=890f3572c...
    let url20 = `https://sr-client-cfg.amplitude.com/config?api_key=890f3572c76e60b39c50bb1571db766c&config_keys=sessionReplay`;
    let params20 = { headers: {
            "accept": "*/*",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res20 = http.get(url20, params20);
    check(res20, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #21: GET https://js.stripe.com/v3...
    let url21 = `https://js.stripe.com/v3`;
    let params21 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res21 = http.get(url21, params21);
    check(res21, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #22: GET https://acdn.mercury.com/next-integrations/integrations/hind...
    let url22 = `https://acdn.mercury.com/next-integrations/integrations/hindsight/1.2.1/hindsight.dynamic.js.gz`;
    let params22 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res22 = http.get(url22, params22);
    check(res22, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #23: POST https://m.stripe.com/6...
    let url23 = `https://m.stripe.com/6`;
    let params23 = { headers: {
            "accept": "*/*",
            "content-type": "text/plain;charset=UTF-8",
            "origin": "https://m.stripe.network",
            "referer": "https://m.stripe.network/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let payload23 = "JTdCJTIydjIlMjIlM0ExJTJDJTIyaWQlMjIlM0ElMjJlNmFlOGI0MWZhMDZlMjIzM2JhMDBkOTNlZjcwNGVmMiUyMiUyQyUyMnQlMjIlM0EzNTUuNCUyQyUyMnRhZyUyMiUzQSUyMiUyNG5wbV9wYWNrYWdlX3ZlcnNpb24lMjIlMkMlMjJzcmMlMjIlM0ElMjJqcyUyMiUyQyUyMmElMjIlM0ElN0IlMjJhJTIyJTNBJTdCJTIydiUyMiUzQSUyMnRydWUlMjIlMkMlMjJ0JTIyJTNBMCU3RCUyQyUyMmIlMjIlM0ElN0IlMjJ2JTIyJTNBJTIyZmFsc2UlMjIlMkMlMjJ0JTIyJTNBMCU3RCUyQyUyMmMlMjIlM0ElN0IlMjJ2JTIyJTNBJTIyZW4tVVMlMjIlMkMlMjJ0JTIyJTNBMC4xJTdEJTJDJTIyZCUyMiUzQSU3QiUyMnYlMjIlM0ElMjJXaW4zMiUyMiUyQyUyMnQlMjIlM0EwLjElN0QlMkMlMjJlJTIyJTNBJTdCJTIydiUyMiUzQSUyMlBERiUyMFZpZXdlciUyQ2ludGVybmFsLXBkZi12aWV3ZXIlMkNhcHBsaWNhdGlvbiUyRnBkZiUyQ3BkZiUyQiUyQnRleHQlMkZwZGYlMkNwZGYlMkMlMjBDaHJvbWUlMjBQREYlMjBWaWV3ZXIlMkNpbnRlcm5hbC1wZGYtdmlld2VyJTJDYXBwbGljYXRpb24lMkZwZGYlMkNwZGYlMkIlMkJ0ZXh0JTJGcGRmJTJDcGRmJTJDJTIwQ2hyb21pdW0lMjBQREYlMjBWaWV3ZXIlMkNpbnRlcm5hbC1wZGYtdmlld2VyJTJDYXBwbGljYXRpb24lMkZwZGYlMkNwZGYlMkIlMkJ0ZXh0JTJGcGRmJTJDcGRmJTJDJTIwTWljcm9zb2Z0JTIwRWRnZSUyMFBERiUyMFZpZXdlciUyQ2ludGVybmFsLXBkZi12aWV3ZXIlMkNhcHBsaWNhdGlvbiUyRnBkZiUyQ3BkZiUyQiUyQnRleHQlMkZwZGYlMkNwZGYlMkMlMjBXZWJLaXQlMjBidWlsdC1pbiUyMFBERiUyQ2ludGVybmFsLXBkZi12aWV3ZXIlMkNhcHBsaWNhdGlvbiUyRnBkZiUyQ3BkZiUyQiUyQnRleHQlMkZwZGYlMkNwZGYlMjIlMkMlMjJ0JTIyJTNBMC45JTdEJTJDJTIyZiUyMiUzQSU3QiUyMnYlMjIlM0ElMjIxOTIwd185OTJoXzI0ZF8xciUyMiUyQyUyMnQlMjIlM0EwJTdEJTJDJTIyZyUyMiUzQSU3QiUyMnYlMjIlM0ElMjIwJTIyJTJDJTIydCUyMiUzQTAlN0QlMkMlMjJoJTIyJTNBJTdCJTIydiUyMiUzQSUyMmZhbHNlJTIyJTJDJTIydCUyMiUzQTAuMSU3RCUyQyUyMmklMjIlM0ElN0IlMjJ2JTIyJTNBJTIyc2Vzc2lvblN0b3JhZ2UtZW5hYmxlZCUyQyUyMGxvY2FsU3RvcmFnZS1lbmFibGVkJTIyJTJDJTIydCUyMiUzQTIuNiU3RCUyQyUyMmolMjIlM0ElN0IlMjJ2JTIyJTNBJTIyMDEwMDEwMDEwMDAxMTAwMDEwMDExMDEwMTEwMDAxMDEwMTAxMDAxMDAxMDExMTExMDExMTExMSUyMiUyQyUyMnQlMjIlM0EzNTEuMyUyQyUyMmF0JTIyJTNBMjQ3JTdEJTJDJTIyayUyMiUzQSU3QiUyMnYlMjIlM0ElMjIlMjIlMkMlMjJ0JTIyJTNBMCU3RCUyQyUyMmwlMjIlM0ElN0IlMjJ2JTIyJTNBJTIyTW96aWxsYSUyRjUuMCUyMChXaW5kb3dzJTIwTlQlMjAxMC4wJTNCJTIwV2luNjQlM0IlMjB4NjQpJTIwQXBwbGVXZWJLaXQlMkY1MzcuMzYlMjAoS0hUTUwlMkMlMjBsaWtlJTIwR2Vja28pJTIwQ2hyb21lJTJGMTM2LjAuMC4wJTIwU2FmYXJpJTJGNTM3LjM2JTIyJTJDJTIydCUyMiUzQTAuMSU3RCUyQyUyMm0lMjIlM0ElN0IlMjJ2JTIyJTNBJTIyJTIyJTJDJTIydCUyMiUzQTAuMSU3RCUyQyUyMm4lMjIlM0ElN0IlMjJ2JTIyJTNBJTIyZmFsc2UlMjIlMkMlMjJ0JTIyJTNBMTE0LjElMkMlMjJhdCUyMiUzQTAuNSU3RCUyQyUyMm8lMjIlM0ElN0IlMjJ2JTIyJTNBJTIyNjE0N2FjMjVmNTczM2ViM2ZhNTg5ZjY2NmMyYWFkNGIlMjIlMkMlMjJ0JTIyJTNBNTQuOCU3RCU3RCUyQyUyMmIlMjIlM0ElN0IlMjJhJTIyJTNBJTIyJTIyJTJDJTIyYiUyMiUzQSUyMmh0dHBzJTNBJTJGJTJGSGtfVFhoUndkaGNTRjZxdFBFcm1JMlg0X1ZjNjJCNFNxcWdMWV96dVhnay5LSGk3QTdXQUhYa1BfMXRmSVNDMlpvYVdNckJFRzFLVk9vcVdneXlVWDl3LmcydTktaHFadkdJcVlKY1BsUGZ3SkFmLXYzUmd5S194MU5wcHpBbEExMk0lMkZjZmJYcXYtbkJqcTdaSjB4a3k2UWlEanpRblpVRHFMZ3NTQ0VXZXpvQkVZJTJGMC1pZEhLOXdXTTBEVVc3QllNU3dHQmhNbDRwNkM3SlVRb0lkcmlDeTkwdyUyMiUyQyUyMmMlMjIlM0ElMjI1c09nN0xhMGxvSENRWjhWdHgwWjh6TU1ETWNVZnh2bmVxRTdVeWwyR1FrJTIyJTJDJTIyZCUyMiUzQSUyMk5BJTIyJTJDJTIyZSUyMiUzQSUyMk5BJTIyJTJDJTIyZiUyMiUzQWZhbHNlJTJDJTIyZyUyMiUzQXRydWUlMkMlMjJoJTIyJTNBdHJ1ZSUyQyUyMmklMjIlM0ElNUIlMjJsb2NhdGlvbiUyMiU1RCUyQyUyMmolMjIlM0ElNUIlNUQlMkMlMjJuJTIyJTNBNDY5LjU5OTk5OTkwNDYzMjU3JTJDJTIydSUyMiUzQSUyMmRlbW8ubWVyY3VyeS5jb20lMjIlMkMlMjJ3JTIyJTNBJTIyMTc2MDAxMjk1MTE4NCUzQTUwMTY5NTk0MTg0MDcwZmU5YTc0YzcxMjJhMTUyNjliYWY3ZTVmNGY2ZDdlYTE4NDQwYjNhMGMxNzk3OGZkYjUlMjIlN0QlMkMlMjJoJTIyJTNBJTIyYzg3ZWU3M2MzMGU3OTQ2ODIxYTMlMjIlN0Q=";
    let res23 = http.post(url23, payload23, params23);
    check(res23, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #24: POST https://aapi.mercury.com/v1/p...
    let url24 = `https://aapi.mercury.com/v1/p`;
    let params24 = { headers: {
            "accept": "*/*",
            "content-type": "text/plain",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let payload24 = "{\"timestamp\":\"2025-10-09T12:29:09.196Z\",\"integrations\":{\"Actions Amplitude\":{\"session_id\":1760012949457}},\"type\":\"page\",\"properties\":{\"path\":\"/accounts/credit\",\"referrer\":\"\",\"search\":\"\",\"title\":\"Mercury | Banking for Startups\",\"url\":\"https://demo.mercury.com/accounts/credit\",\"environment\":\"demo\",\"gitSha\":\"107f558846c1f9dfbc002ba22e35fff0262b501f\",\"gitCommitDate\":\"2025-10-09T10:54:44.000Z\",\"urlParams\":{},\"qs\":{},\"viewportWidth\":1904,\"isDemoCustomized\":false,\"colorMode\":\"light\",\"name\":\"demo-accounts/credit\"},\"name\":\"demo-accounts/credit\",\"context\":{\"page\":{\"path\":\"/accounts/credit\",\"referrer\":\"\",\"search\":\"\",\"title\":\"Mercury | Banking for Startups\",\"url\":\"https://demo.mercury.com/accounts/credit\"},\"userAgent\":\"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36\",\"userAgentData\":{\"brands\":[{\"brand\":\"Not.A/Brand\",\"version\":\"99\"},{\"brand\":\"Chromium\",\"version\":\"136\"}],\"mobile\":false,\"platform\":\"Windows\"},\"locale\":\"en-US\",\"library\":{\"name\":\"analytics.js\",\"version\":\"npm:next-1.73.0\"},\"timezone\":\"UTC\"},\"messageId\":\"ajs-next-1760012949196-8e12840c-53bd-4327-935b-3b00986ae370\",\"anonymousId\":\"d18e1284-0c53-4d23-a713-5b3b00986ae3\",\"writeKey\":\"GH5pEFkoRDgA3WeDpHMdUk1GIxJwrKh5\",\"userId\":null,\"sentAt\":\"2025-10-09T12:29:09.697Z\",\"_metadata\":{\"bundled\":[\"Bing Ads\",\"Facebook Pixel\",\"Google AdWords New\",\"Google Tag Manager\",\"Hindsight\",\"Segment.io\",\"Visual Tagger\"],\"unbundled\":[\"Amplitude\",\"Customer.io\",\"Google Analytics\",\"Marketo V2\"],\"bundledIds\":[\"6418bede9da2f9f1d824a15c\",\"5d92e0e599ef4f454d509b0d\",\"620fe2368d00ae52ee1a26a1\",\"63cf2e334c15be7ba51371c5\",\"653fc53af0eda49016c4e5d1\",\"5d886e352b89bf30bfb66e0c\"]}}";
    let res24 = http.post(url24, payload24, params24);
    check(res24, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #25: GET https://acdn.mercury.com/next-integrations/integrations/goog...
    let url25 = `https://acdn.mercury.com/next-integrations/integrations/google-tag-manager/2.5.1/google-tag-manager.dynamic.js.gz`;
    let params25 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res25 = http.get(url25, params25);
    check(res25, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #26: GET https://patchright-init-script-inject.internal/...
    let url26 = `https://patchright-init-script-inject.internal/`;
    let params26 = { headers: {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res26 = http.get(url26, params26);
    check(res26, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #27: POST https://events.launchdarkly.com/events/diagnostic/66159a6a39...
    let url27 = `https://events.launchdarkly.com/events/diagnostic/66159a6a3964210fbe4f0070`;
    let params27 = { headers: {
            "accept": "*/*",
            "content-type": "application/json",
            "origin": "https://demo.mercury.com",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "x-launchdarkly-user-agent": "JSClient/3.5.0",
            "x-launchdarkly-wrapper": "react-client-sdk/3.6.0",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let payload27 = JSON.stringify({
    "kind": "diagnostic-combined",
    "id": {
        "diagnosticId": "8b314290-a50b-11f0-8047-37b74e4508ac",
        "sdkKeySuffix": "4f0070"
    },
    "creationDate": 1760012944700,
    "dataSinceDate": 1760012944697,
    "droppedEvents": 0,
    "eventsInLastBatch": 0,
    "streamInits": [],
    "sdk": {
        "name": "js-client-sdk",
        "version": "3.5.0",
        "wrapperName": "react-client-sdk",
        "wrapperVersion": "3.6.0"
    },
    "configuration": {
        "customBaseURI": true,
        "customStreamURI": true,
        "customEventsURI": false,
        "eventsCapacity": 1000,
        "eventsFlushIntervalMillis": 2000,
        "reconnectTimeMillis": 1000,
        "streamingDisabled": true,
        "allAttributesPrivate": false,
        "diagnosticRecordingIntervalMillis": 900000,
        "usingSecureMode": false,
        "bootstrapMode": true,
        "fetchGoalsDisabled": false,
        "sendEventsOnlyForVariation": true
    },
    "platform": {
        "name": "JS"
    }
});
    let res27 = http.post(url27, payload27, params27);
    check(res27, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #28: GET https://acdn.mercury.com/next-integrations/integrations/visu...
    let url28 = `https://acdn.mercury.com/next-integrations/integrations/visual-tagger/0.3.5/visual-tagger.dynamic.js.gz`;
    let params28 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res28 = http.get(url28, params28);
    check(res28, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #29: GET https://patchright-init-script-inject.internal/...
    let url29 = `https://patchright-init-script-inject.internal/`;
    let params29 = { headers: {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "referer": "https://demo.mercury.com/",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res29 = http.get(url29, params29);
    check(res29, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #30: GET https://m.stripe.network/out-4.5.45.js...
    let url30 = `https://m.stripe.network/out-4.5.45.js`;
    let params30 = { headers: {
            "accept": "*/*",
            "referer": "https://m.stripe.network/inner.html",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res30 = http.get(url30, params30);
    check(res30, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #31: GET https://cdn.taboola.com/scripts/eid.es5.js...
    let url31 = `https://cdn.taboola.com/scripts/eid.es5.js`;
    let params31 = { headers: {
            "referer": "https://demo.mercury.com/"
        } };
    let res31 = http.get(url31, params31);
    check(res31, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #32: POST https://q.stripe.com/csp-report...
    let url32 = `https://q.stripe.com/csp-report`;
    let params32 = { headers: {
            "accept": "*/*",
            "content-type": "application/csp-report",
            "origin": "https://js.stripe.com",
            "referer": "https://js.stripe.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let payload32 = "{\"csp-report\":{\"document-uri\":\"https://js.stripe.com/v3/m-outer-3437aaddcdf6922d623e172c2d6f9278.html\",\"referrer\":\"https://demo.mercury.com/\",\"violated-directive\":\"script-src-elem\",\"effective-directive\":\"script-src-elem\",\"original-policy\":\"base-uri 'none'; connect-src 'self' https://r.stripe.com; default-src 'self'; font-src 'none'; form-action 'none'; frame-src https://m.stripe.network; img-src https://q.stripe.com; media-src 'none'; object-src 'none'; script-src 'self'; style-src 'self'; worker-src 'none'; report-uri https://q.stripe.com/csp-report\",\"disposition\":\"report\",\"blocked-uri\":\"inline\",\"line-number\":1,\"source-file\":\"https://js.stripe.com/v3/m-outer-3437aaddcdf6922d623e172c2d6f9278.html\",\"status-code\":200,\"script-sample\":\"\"}}";
    let res32 = http.post(url32, payload32, params32);
    check(res32, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #33: GET https://snap.licdn.com/li.lms-analytics/insight.min.js...
    let url33 = `https://snap.licdn.com/li.lms-analytics/insight.min.js`;
    let params33 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res33 = http.get(url33, params33);
    check(res33, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #34: GET https://acdn.mercury.com/next-integrations/integrations/goog...
    let url34 = `https://acdn.mercury.com/next-integrations/integrations/google-adwords-new/1.3.0/google-adwords-new.dynamic.js.gz`;
    let params34 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res34 = http.get(url34, params34);
    check(res34, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #35: GET https://demo.mercury.com/webfonts/PPNeueMontreal-Variable.wo...
    let url35 = `https://demo.mercury.com/webfonts/PPNeueMontreal-Variable.woff`;
    let params35 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/accounts/credit",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res35 = http.get(url35, params35);
    check(res35, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #36: GET https://acdn.mercury.com/next-integrations/actions/amplitude...
    let url36 = `https://acdn.mercury.com/next-integrations/actions/amplitude-plugins/ea20d1af3c8baa2ea75e.js`;
    let params36 = { headers: {
            "accept": "*/*",
            "referer": "https://demo.mercury.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        } };
    let res36 = http.get(url36, params36);
    check(res36, { 'status is 200': (r) => r.status === 200 });
    sleep(1);

    // Request #37: GET https://cdn.taboola.com/scripts/cds-pips.js...
    let url37 = `https://cdn.taboola.com/scripts/cds-pips.js`;
    let params37 = { headers: {
            "referer": "https://demo.mercury.com/"
        } };
    let res37 = http.get(url37, params37);
    check(res37, { 'status is 200': (r) => r.status === 200 });
    sleep(1);
  });
}