# Watchdog Heartbeat Integration

## Current truth
The Cloudflare Worker is configured to receive authenticated heartbeats. A successful `/health` response with `ready-for-heartbeats` confirms the KV binding and ingest secret are visible to the Worker. A `/status` response with all components `not_connected` means no production component has sent a heartbeat yet.

This document defines the integration contract. It does not claim that any producer is deployed.

## Endpoint contract
- Method: `POST`
- Path: `/heartbeat`
- Content-Type: `application/json`
- Authentication: `Authorization: Bearer <WATCHDOG_INGEST_TOKEN>`
- Recommended interval: 900 seconds (15 minutes)
- Stale threshold: 1200 seconds (20 minutes)
- Worker retains the latest heartbeat for 86400 seconds (24 hours).

Request body:
```json
{
  "component": "scene_generation",
  "status": "online",
  "detail": "Optional short diagnostic"
}
```

Allowed component IDs:
- `gpu_worker`
- `scene_generation`
- `visual_qa`
- `audio_qa`
- `repair_loop`
- `final_master_qa`
- `review_storage`

Allowed statuses: `online`, `degraded`, `offline`.

A successful request returns `accepted: true`. A 401 means the bearer token is absent or incorrect. A 400 means the component/status or JSON body is invalid. A 503 means the Worker is missing required configuration.

## Producer requirements
1. Each real service sends its own heartbeat only after its own startup/self-check succeeds.
2. Heartbeats must reflect real service state; never send a synthetic `online` heartbeat just to make the dashboard look green.
3. On a recoverable fault, report `degraded`; on a stopped/unavailable service, report `offline`.
4. Keep the token in the service's secret/environment manager. Never commit it, put it in a workflow file, or send it in chat.
5. Retry transient network errors with bounded backoff. Do not retry 4xx responses indefinitely.
6. Stop sending heartbeats when the process shuts down. A missing heartbeat will become `stale` after 20 minutes.

## Example producer (Node.js)
```js
async function sendHeartbeat({ watchdogUrl, token, component, status, detail }) {
  const response = await fetch(new URL("/heartbeat", watchdogUrl), {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${token}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ component, status, detail })
  });

  if (!response.ok) {
    throw new Error(`Watchdog heartbeat failed: HTTP ${response.status}`);
  }
  return response.json();
}
```

## Integration order
Integrate only after each corresponding real service exists and has a tested health check:
1. GPU/video worker
2. Scene generation
3. Visual QA
4. Audio QA
5. Repair loop
6. Final master QA
7. Review storage (only after Google Drive delivery is genuinely connected and tested)

## Important limitations
- The Watchdog currently records and classifies heartbeats; it does not actively probe services, restart workers, or repair production errors.
- No GPU worker, generation service, QA services, repair service, final-master service, or verified Google Drive delivery endpoint is currently configured in this repository.
- Do not invent service URLs or send heartbeats on behalf of services that are not running.
- Do not enable paid infrastructure or billing to complete this integration.
