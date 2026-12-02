# Auto-healing and auto-correction

## What is automated
- CI failed jobs are retried once (only once per original run).
- After the retry is exhausted, the auto-correct workflow downloads failed logs.
- The repair engine only applies exact, allowlisted deterministic fixes. Unknown signatures are left untouched.
- A successful repair is committed to an isolated branch and opened as a pull request. CI must pass before a human merges it.
- Watchdog health is checked every 15 minutes. If unhealthy, GitHub Actions redeploys the Cloudflare Worker as a restart and probes health again.

## Required GitHub Actions secrets
Set these repository secrets in Settings -> Secrets and variables -> Actions:
- WATCHDOG_HEALTH_URL: exact public HTTPS /health URL for the deployed Worker.
- CLOUDFLARE_API_TOKEN: scoped token with Cloudflare Workers Scripts edit/deploy permission.
- CLOUDFLARE_ACCOUNT_ID: Cloudflare account ID.

No secret values belong in source control. If `WATCHDOG_HEALTH_URL` is missing, the watchdog workflow fails visibly rather than returning a misleading green success. If Cloudflare credentials or Worker KV/token bindings are missing, deployment/recovery cannot complete and the run fails visibly.

## Safety boundaries
- One automatic CI retry maximum.
- No arbitrary AI-generated source edits.
- Only allowlisted exact-pattern fixes.
- All code repairs go through a branch and pull request; a human must review and merge. Automatic PR merge is disabled.
- Production deploy only runs from the configured Cloudflare Worker source.
- YouTube publishing and episode approval are not part of this automation.
- A successful watchdog HTTP health check does not prove GPU, scene generation, visual QA, audio QA, or video rendering are healthy; those require authenticated component heartbeats.
