const COMPONENTS = [
  { id: "gpu_worker", name: "GPU / Video Worker" },
  { id: "scene_generation", name: "Scene Generation" },
  { id: "visual_qa", name: "Visual QA" },
  { id: "audio_qa", name: "Audio QA" },
  { id: "repair_loop", name: "Repair Loop" },
  { id: "final_master_qa", name: "Final Master QA" },
  { id: "review_storage", name: "Review Storage / Google Drive" }
];

const json = (data, status = 200) => new Response(JSON.stringify(data, null, 2), {
  status,
  headers: {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store"
  }
});

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const kvReady = Boolean(env.WATCHDOG_KV);
    const tokenReady = Boolean(env.WATCHDOG_INGEST_TOKEN);

    if (url.pathname === "/health" && request.method === "GET") {
      return json({
        status: "online",
        service: "velvet-watchdog",
        monitoring: kvReady && tokenReady ? "ready-for-heartbeats" : "pending-configuration",
        heartbeat_storage: kvReady ? "configured" : "not-configured",
        heartbeat_auth: tokenReady ? "configured" : "not-configured",
        message: kvReady && tokenReady
          ? "Watchdog is ready to receive authenticated component heartbeats"
          : "Monitoring requires a KV binding named WATCHDOG_KV and a secret named WATCHDOG_INGEST_TOKEN"
      });
    }

    if (url.pathname === "/status" && request.method === "GET") {
      if (!kvReady) {
        return json({
          monitoring: "not-configured",
          components: COMPONENTS.map(component => ({
            ...component,
            status: "not_connected",
            last_seen: null
          })),
          required_configuration: ["KV namespace binding: WATCHDOG_KV"]
        }, 503);
      }

      const now = Date.now();
      const components = await Promise.all(COMPONENTS.map(async component => {
        const raw = await env.WATCHDOG_KV.get("heartbeat:" + component.id);
        if (!raw) {
          return { ...component, status: "not_connected", last_seen: null };
        }

        let heartbeat;
        try {
          heartbeat = JSON.parse(raw);
        } catch {
          return { ...component, status: "invalid_heartbeat", last_seen: null };
        }

        const ageMs = now - Date.parse(heartbeat.last_seen);
        const fresh = Number.isFinite(ageMs) && ageMs >= 0 && ageMs <= 20 * 60 * 1000;
        return {
          ...component,
          status: fresh ? heartbeat.status : "stale",
          last_seen: heartbeat.last_seen,
          detail: heartbeat.detail || null
        };
      }));

      return json({
        monitoring: tokenReady ? "active" : "heartbeat_auth_not_configured",
        stale_after_seconds: 1200,
        recommended_heartbeat_interval_seconds: 900,
        components
      });
    }

    if (url.pathname === "/heartbeat" && request.method === "POST") {
      if (!kvReady || !tokenReady) {
        return json({
          error: "monitoring_not_configured",
          required_configuration: [
            ...(!kvReady ? ["KV namespace binding: WATCHDOG_KV"] : []),
            ...(!tokenReady ? ["Secret: WATCHDOG_INGEST_TOKEN"] : [])
          ]
        }, 503);
      }

      if (request.headers.get("Authorization") !== "Bearer " + env.WATCHDOG_INGEST_TOKEN) {
        return json({ error: "unauthorized" }, 401);
      }

      const declaredLength = Number(request.headers.get("Content-Length") || 0);
      if (declaredLength > 2048) return json({ error: "payload_too_large" }, 413);

      let body;
      try {
        const raw = await request.text();
        if (raw.length > 2048) return json({ error: "payload_too_large" }, 413);
        body = JSON.parse(raw);
      } catch {
        return json({ error: "invalid_json" }, 400);
      }

      if (!body || typeof body !== "object" || Array.isArray(body)) {
        return json({ error: "invalid_payload" }, 400);
      }

      const component = COMPONENTS.find(item => item.id === body.component);
      const allowedStatuses = ["online", "degraded", "offline"];
      if (!component || !allowedStatuses.includes(body.status)) {
        return json({
          error: "invalid_component_or_status",
          allowed_components: COMPONENTS.map(item => item.id),
          allowed_statuses: allowedStatuses
        }, 400);
      }

      const heartbeat = {
        component: component.id,
        status: body.status,
        last_seen: new Date().toISOString(),
        detail: typeof body.detail === "string" ? body.detail.slice(0, 200) : null
      };

      await env.WATCHDOG_KV.put(
        "heartbeat:" + component.id,
        JSON.stringify(heartbeat),
        { expirationTtl: 86400 }
      );

      return json({ accepted: true, heartbeat });
    }

    if (url.pathname === "/" && request.method === "GET") {
      return new Response("Velvet Watchdog is running.", {
        headers: { "Content-Type": "text/plain; charset=utf-8" }
      });
    }

    return json({ error: "not_found" }, 404);
  }
};
