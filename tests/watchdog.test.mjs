import test from "node:test";
import assert from "node:assert/strict";
import worker from "../watchdog/src/index.js";

const TOKEN = "test-only-token-never-use-in-production";

function makeEnv(seed = {}) {
  const values = new Map(Object.entries(seed));
  return {
    WATCHDOG_INGEST_TOKEN: TOKEN,
    WATCHDOG_KV: {
      async get(key) { return values.get(key) ?? null; },
      async put(key, value) { values.set(key, value); }
    }
  };
}

async function call(path, { method = "GET", body, token = TOKEN } = {}, env = makeEnv()) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (token !== null) headers.Authorization = `Bearer ${token}`;
  const request = new Request(`https://watchdog.test${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body)
  });
  const response = await worker.fetch(request, env);
  return { response, data: await response.json() };
}

test("health reports configured monitoring dependencies", async () => {
  const { response, data } = await call("/health");
  assert.equal(response.status, 200);
  assert.equal(data.status, "online");
  assert.equal(data.monitoring, "ready-for-heartbeats");
});

test("status lists all seven components as disconnected initially", async () => {
  const { data } = await call("/status");
  assert.equal(data.monitoring, "active");
  assert.equal(data.components.length, 7);
  assert.ok(data.components.every(item => item.status === "not_connected"));
});

test("heartbeat rejects missing or incorrect bearer token", async () => {
  const { response, data } = await call("/heartbeat", {
    method: "POST",
    body: { component: "scene_generation", status: "online" },
    token: "wrong-token"
  });
  assert.equal(response.status, 401);
  assert.equal(data.error, "unauthorized");
});

test("heartbeat rejects null and array payloads safely", async () => {
  for (const body of [null, []]) {
    const { response, data } = await call("/heartbeat", { method: "POST", body });
    assert.equal(response.status, 400);
    assert.equal(data.error, "invalid_payload");
  }
});

test("heartbeat rejects unknown components and invalid statuses", async () => {
  for (const body of [
    { component: "made_up_worker", status: "online" },
    { component: "scene_generation", status: "green" }
  ]) {
    const { response } = await call("/heartbeat", { method: "POST", body });
    assert.equal(response.status, 400);
  }
});

test("valid heartbeat is stored and appears in status", async () => {
  const env = makeEnv();
  const { response, data } = await call("/heartbeat", {
    method: "POST",
    body: { component: "scene_generation", status: "degraded", detail: "CI integration test" }
  }, env);
  assert.equal(response.status, 200);
  assert.equal(data.accepted, true);
  assert.equal(data.heartbeat.component, "scene_generation");

  const status = await call("/status", {}, env);
  const component = status.data.components.find(item => item.id === "scene_generation");
  assert.equal(component.status, "degraded");
  assert.equal(component.detail, "CI integration test");
});
