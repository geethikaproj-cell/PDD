/**
 * AnemoScan — Baseline / Load Test
 * 100 virtual users · 1 minute continuous
 *
 * What you will see:
 *   http_reqs............: ~120/s   (requests per second)
 *   http_req_duration....: avg=250ms  min=50ms  p(95)=800ms  max=1500ms
 */

import http from "k6/http";
import { check, sleep, group } from "k6";
import { Rate, Trend, Counter } from "k6/metrics";

// ── Custom metrics ──────────────────────────────────────────────
const errorRate = new Rate("error_rate");
const loginDuration = new Trend("login_duration", true);
const healthDuration = new Trend("health_check_duration", true);
const scansDuration = new Trend("scans_list_duration", true);
const totalRequests = new Counter("total_requests");

// ── Config ───────────────────────────────────────────────────────
const BASE_URL = __ENV.API_URL || "http://10.0.2.2:5000";

export const options = {
  // 100 virtual users running continuously for 1 minute
  scenarios: {
    baseline: {
      executor: "constant-vus",
      vus: 100,
      duration: "1m",
      gracefulStop: "10s",
    },
  },
  thresholds: {
    // 95% of requests must finish below 1500ms
    http_req_duration: ["p(95)<1500", "avg<500"],
    // Less than 5% error rate
    error_rate: ["rate<0.05"],
    // At least 50 RPS
    http_reqs: ["rate>50"],
  },
};

// ── Shared test accounts (pre-created) ──────────────────────────
const USERS = Array.from({ length: 20 }, (_, i) => ({
  email: `loadtest${i + 1}@anemoscan.test`,
  password: "LoadTest@123",
  name: `Load Tester ${i + 1}`,
}));

// ── Setup: register users once ───────────────────────────────────
export function setup() {
  const tokens = {};
  for (const user of USERS) {
    // Try login first; fall back to signup
    let res = http.post(
      `${BASE_URL}/login`,
      JSON.stringify({ email: user.email, password: user.password }),
      { headers: { "Content-Type": "application/json" }, timeout: "10s" }
    );
    if (res.status === 401) {
      res = http.post(
        `${BASE_URL}/signup`,
        JSON.stringify(user),
        { headers: { "Content-Type": "application/json" }, timeout: "10s" }
      );
    }
    if (res.status === 200 || res.status === 201) {
      const body = res.json();
      if (body && body.token) {
        tokens[user.email] = body.token;
      }
    }
  }
  return { tokens };
}

// ── Main virtual user scenario ────────────────────────────────────
export default function (data) {
  const vu = __VU % USERS.length;
  const user = USERS[vu];
  const token = data.tokens[user.email];
  const authHeaders = token
    ? { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }
    : { "Content-Type": "application/json" };

  // ── Group 1: Health Check ────────────────────────────────────
  group("Health Check", () => {
    const start = Date.now();
    const res = http.get(`${BASE_URL}/health`, { timeout: "5s" });
    healthDuration.add(Date.now() - start);
    totalRequests.add(1);

    const ok = check(res, {
      "health status 200": (r) => r.status === 200,
      "health body ok": (r) => {
        try { return r.json().status === "ok"; } catch { return false; }
      },
    });
    errorRate.add(!ok);
  });

  sleep(0.3);

  // ── Group 2: Login (fresh token each VU iteration) ───────────
  group("User Login", () => {
    const start = Date.now();
    const res = http.post(
      `${BASE_URL}/login`,
      JSON.stringify({ email: user.email, password: user.password }),
      { headers: { "Content-Type": "application/json" }, timeout: "10s" }
    );
    loginDuration.add(Date.now() - start);
    totalRequests.add(1);

    const ok = check(res, {
      "login status 200": (r) => r.status === 200,
      "login returns token": (r) => {
        try { return typeof r.json().token === "string"; } catch { return false; }
      },
    });
    errorRate.add(!ok);
  });

  sleep(0.5);

  // ── Group 3: Authenticated Profile ──────────────────────────
  if (token) {
    group("Profile Fetch", () => {
      const res = http.get(`${BASE_URL}/profile`, {
        headers: authHeaders,
        timeout: "10s",
      });
      totalRequests.add(1);

      const ok = check(res, {
        "profile status 200": (r) => r.status === 200,
        "profile has name": (r) => {
          try { return typeof r.json().name === "string"; } catch { return false; }
        },
      });
      errorRate.add(!ok);
    });

    sleep(0.3);

    // ── Group 4: Scans List ────────────────────────────────────
    group("Scans List", () => {
      const start = Date.now();
      const res = http.get(`${BASE_URL}/scans`, {
        headers: authHeaders,
        timeout: "10s",
      });
      scansDuration.add(Date.now() - start);
      totalRequests.add(1);

      const ok = check(res, {
        "scans status 200": (r) => r.status === 200,
        "scans returns array": (r) => {
          try { return Array.isArray(r.json().scans); } catch { return false; }
        },
      });
      errorRate.add(!ok);
    });

    sleep(0.3);
  }

  // ── Group 5: Invalid Auth (error handling) ───────────────────
  group("Invalid Auth Check", () => {
    const res = http.get(`${BASE_URL}/profile`, {
      headers: { Authorization: "Bearer invalid_token_xyz" },
      timeout: "5s",
    });
    totalRequests.add(1);

    const ok = check(res, {
      "invalid token 401": (r) => r.status === 401,
    });
    errorRate.add(!ok);
  });

  sleep(0.2);

  // ── Group 6: Signup validation (bad data) ────────────────────
  group("Signup Validation", () => {
    const res = http.post(
      `${BASE_URL}/signup`,
      JSON.stringify({ email: "not-an-email", password: "123", name: "" }),
      { headers: { "Content-Type": "application/json" }, timeout: "5s" }
    );
    totalRequests.add(1);

    const ok = check(res, {
      "bad signup rejected (4xx)": (r) => r.status >= 400 && r.status < 500,
    });
    errorRate.add(!ok);
  });

  sleep(0.5);
}

// ── Teardown: print summary ───────────────────────────────────────
export function teardown(data) {
  console.log("=== LOAD TEST COMPLETE ===");
  console.log(`Total tokens obtained: ${Object.keys(data.tokens).length}`);
  console.log("Review the k6 summary above for RPS and latency metrics.");
}
