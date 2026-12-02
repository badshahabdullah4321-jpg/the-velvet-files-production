const COMPONENTS = [
  { id: "gpu_worker", name: "GPU / Video Worker" },
  { id: "scene_generation", name: "Scene Generation" },
  { id: "visual_qa", name: "Visual QA" },
  { id: "audio_qa", name: "Audio QA" },
  { id: "repair_loop", name: "Repair Loop" },
  { id: "final_master_qa", name: "Final Master QA" },
  { id: "review_storage", name: "Review Storage / Google Drive" }
];

const ACCOUNT_ID = "6296ac7d265804dd0533760acfab65ec";
const SCRIPT_NAME = "velvet-watchdog";
const GITHUB_ISSUER = "https://token.actions.githubusercontent.com";
const GITHUB_AUDIENCE = "velvet-watchdog-recovery";
const ALLOWED_REPOSITORY = "badshahabdullah4321-jpg/the-velvet-files-production";
const ALLOWED_WORKFLOW = `${ALLOWED_REPOSITORY}/.github/workflows/watchdog-restart.yml@refs/heads/main`;

const json = (data, status = 200) => new Response(JSON.stringify(data, null, 2), {
  status,
  headers: {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store"
  }
});

function decodeBase64Url(value) {
  const base64 = value.replace(/-/g, "+").replace(/_/g, "/");
  const padded = base64 + "=".repeat((4 - base64.length % 4) % 4);
  const binary = atob(padded);
  return Uint8Array.from(binary, char => char.charCodeAt(0));
}

async function verifyGitHubOidc(jwt) {
  if (!jwt || jwt.length > 12000) return null;
  const parts = jwt.split(".");
  if (parts.length !== 3) return null;

  let header;
  let claims;
  try {
    header = JSON.parse(new TextDecoder().decode(decodeBase64Url(parts[0])));
    claims = JSON.parse(new TextDecoder().decode(decodeBase64Url(parts[1])));
  } catch {
    return null;
  }

  if (header.alg !== "RS256" || typeof header.kid !== "string") return null;
  const now = Math.floor(Date.now() / 1000);
  const audienceOk = claims.aud === GITHUB_AUDIENCE ||
    (Array.isArray(claims.aud) && claims.aud.includes(GITHUB_AUDIENCE));
  if (
    claims.iss !== GITHUB_ISSUER ||
    !audienceOk ||
    claims.repository !== ALLOWED_REPOSITORY ||
    claims.ref !== "refs/heads/main" ||
    claims.workflow_ref !== ALLOWED_WORKFLOW ||
    !Number.isFinite(claims.exp) || claims.exp <= now ||
    (Number.isFinite(claims.nbf) && claims.nbf > now + 30)
  ) return null;

  try {
    const jwksResponse = await fetch(`${GITHUB_ISSUER}/.well-known/jwks`, {
      headers: { "Accept": "application/json" },
      cf: { cacheTtl: 300, cacheEverything: true }
    });
    if (!jwksResponse.ok) return null;
    const jwks = await jwksResponse.json();
    const jwk = jwks.keys?.find(key => key.kid === header.kid && key.kty === "RSA");
    if (!jwk) return null;
    const publicKey = await crypto.subtle.importKey(
      "jwk",
      jwk,
      { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
      false,
      ["verify"]
    );
    const signedContent = new TextEncoder().encode(`${parts[0]}.${parts[1]}`);
    const signatureOk = await crypto.subtle.verify(
      "RSASSA-PKCS1-v1_5",
      publicKey,
      decodeBase64Url(parts[2]),
      signedContent
    );
    return signatureOk ? claims : null;
  } catch {
    return null;
  }
}

async function recoverWorker(env) {
  if (!env.CF_API_TOKEN) {
    return json({ error: "recovery_token_not_configured" }, 503);
  }

  const lockKey = "recovery:last_attempt";
  const previous = await env.WATCHDOG_KV.get(lockKey);
  if (previous && Date.now() - Date.parse(previous) < 5 * 60 * 1000) {
    return json({ error: "recovery_rate_limited", last_attempt: previous }, 429);
  }

  const apiHeaders = {
    "Authorization": `Bearer ${env.CF_API_TOKEN}`,
    "Content-Type": "application/json"
  };
  const deploymentsResponse = await fetch(
    `https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/workers/scripts/${SCRIPT_NAME}/deployments`,
    { headers: apiHeaders }
  );
  const deploymentsBody = await deploymentsResponse.json();
  if (!deploymentsResponse.ok || !deploymentsBody.success) {
    return json({ error: "could_not_read_active_deployment", cloudflare_errors: deploymentsBody.errors || [] }, 502);
  }

  const activeDeployment = deploymentsBody.result?.deployments?.[0];
  const versions = activeDeployment?.versions;
  if (!Array.isArray(versions) || !versions.length ||
      versions.some(version => !version.version_id || !Number.isFinite(version.percentage)) ||
      Math.abs(versions.reduce((sum, version) => sum + version.percentage, 0) - 100) > 0.001) {
    return json({ error: "active_deployment_versions_unavailable" }, 503);
  }

  await env.WATCHDOG_KV.put(lockKey, new Date().toISOString(), { expirationTtl: 600 });
  const deployResponse = await fetch(
    `https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/workers/scripts/${SCRIPT_NAME}/deployments`,
    {
      method: "POST",
      headers: apiHeaders,
      body: JSON.stringify({
        strategy: "percentage",
        versions,
        annotations: {
          "workers/message": "Authenticated GitHub Actions watchdog recovery",
          "workers/triggered_by": "api"
        }
      })
    }
  );
  const deployBody = await deployResponse.json();
  if (!deployResponse.ok || !deployBody.success) {
    return json({ error: "redeployment_failed", cloudflare_errors: deployBody.errors || [] }, 502);
  }

  return json({
    recovered: true,
    deployment_id: deployBody.result?.id,
    versions: deployBody.result?.versions,
    triggered_by: "verified_github_actions_oidc"
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const kvReady = Boolean(env.WATCHDOG_KV);
    const ingestTokenReady = Boolean(env.WATCHDOG_INGEST_TOKEN);
    const recoveryTokenReady = Boolean(env.CF_API_TOKEN);

    if (url.pathname === "/health" && request.method === "GET") {
      return json({
        status: "online",
        service: "velvet-watchdog",
        monitoring: kvReady && ingestTokenReady ? "ready-for-heartbeats" : "pending-configuration",
        heartbeat_storage: kvReady ? "configured" : "not-configured",
        heartbeat_auth: ingestTokenReady ? "configured" : "not-configured",
        automatic_recovery: recoveryTokenReady ? "configured" : "not-configured",
        message: kvReady && ingestTokenReady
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
        if (!raw) return { ...component, status: "not_connected", last_seen: null };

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
        monitoring: ingestTokenReady ? "active" : "heartbeat_auth_not_configured",
        stale_after_seconds: 1200,
        recommended_heartbeat_interval_seconds: 900,
        components
      });
    }

    if (url.pathname === "/heartbeat" && request.method === "POST") {
      if (!kvReady || !ingestTokenReady) {
        return json({
          error: "monitoring_not_configured",
          required_configuration: [
            ...(!kvReady ? ["KV namespace binding: WATCHDOG_KV"] : []),
            ...(!ingestTokenReady ? ["Secret: WATCHDOG_INGEST_TOKEN"] : [])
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

    if (url.pathname === "/recover" && request.method === "POST") {
      if (!kvReady || !recoveryTokenReady) {
        return json({ error: "recovery_not_configured" }, 503);
      }
      const authorization = request.headers.get("Authorization") || "";
      const jwt = authorization.startsWith("Bearer ") ? authorization.slice(7) : "";
      const claims = await verifyGitHubOidc(jwt);
      if (!claims) return json({ error: "unauthorized_github_oidc" }, 401);
      return recoverWorker(env);
    }

    if (url.pathname === "/" && request.method === "GET") {
      return new Response("Velvet Watchdog is running.", {
        headers: { "Content-Type": "text/plain; charset=utf-8" }
      });
    }

    return json({ error: "not_found" }, 404);
  }
};
