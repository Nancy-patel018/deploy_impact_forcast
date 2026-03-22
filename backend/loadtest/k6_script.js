import { check, sleep } from 'k6';
import http from 'k6/http';

export const options = {
  stages: [
    { duration: '30s', target: 20 },
    { duration: '1m', target: 20 },
    { duration: '20s', target: 0 },
  ],
};

export default function () {
  const res = http.get(__ENV.URL || 'https://api.example.com');
  check(res, { 'status was 200': (r) => r.status == 200 });
  sleep(1);
}
