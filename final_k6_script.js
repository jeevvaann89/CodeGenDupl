import http from 'k6/http';
import { check, group, sleep } from 'k6';
import { SharedArray } from 'k6/data';
import { parseHTML } from 'k6/html';

// Load correlation candidates and configuration
const correlationCandidates = new SharedArray('correlationCandidates', () => {
  return {
    sendMoneySessionId: '6d501d8e-d6d4-4d1d-b428-d3bff2aead62',
    viewportWidth: '1904',
    environment: 'demo',
    paymentMethod: 'electronic',
    paymentAmount: '100',
    group: 'payments/insights'
  };
});

export let options = {
  stages: [
    { duration: '1m', target: 10 }, // ramp-up
    { duration: '5m', target: 10 }, // steady load
    { duration: '1m', target: 0 },  // ramp-down
  ],
  thresholds: {
    http_req_failed: ['rate<1'], // Checks percentage of failed requests
    http_req_duration: ['p(95)<500'], // 95% of requests should be below 500ms
  },
};

export default function () {
  let sessionId = correlationCandidates.sendMoneySessionId;
  let viewportWidth = correlationCandidates.viewportWidth;
  let environment = correlationCandidates.environment;
  let paymentMethod = correlationCandidates.paymentMethod;
  let paymentAmount = correlationCandidates.paymentAmount;
  let group = correlationCandidates.group;

  group('Step 1: Load recipient details page', () => {
    let res = http.get(
      `https://demo.mercury.com/send-money/pay/recipient-details`,
      {
        headers: {
          Referer: `https://demo.mercury.com/payments`
        },
      }
    );

    check(res, {
      'is status 200': (r) => r.status === 200,
      'has specific element': (r) =>
        parseHTML(r.body)
          .find('title')
          .text()
          .includes('Banking for Startups'),
    });

    sleep(1);
  });
}