# Production Readiness — 2026-12-02

This file records verified state only. A passing control-plane test is not evidence that video production workers are installed or running.

## Verified today

- Cloudflare Watchdog `/health`: HTTP 200; service online; KV heartbeat storage and bearer-token configuration detected.
- Cloudflare Watchdog `/status`: HTTP 200; monitoring active; all 7 registered components returned.
- GitHub Actions Watchdog integration check: PASS.
- Watchdog unit tests: 6 passed, 0 failed.
- Heartbeat freshness rule: 1,200 seconds; recommended reporting interval: 900 seconds.

## Component state from the latest live check

| Component | Latest observed state | Evidence required to mark connected |
|---|---|---|
| GPU / Video Worker | NOT_CONNECTED | Real worker process reports an authenticated heartbeat after a CUDA/model preflight |
| Scene Generation | NOT_CONNECTED | Successful test scene generated and artifact reference returned |
| Visual QA | NOT_CONNECTED | Configured evaluator returns evidence-backed PASS/FAIL |
| Audio QA | NOT_CONNECTED | Configured evaluator returns evidence-backed PASS/FAIL |
| Repair Loop | NOT_CONNECTED | Controlled test proves targeted retry and hard stop at 3 attempts |
| Final Master QA | NOT_CONNECTED | Test master passes resolution, aspect ratio, duration, audio, and continuity checks |
| Review Storage / Google Drive | NOT_CONNECTED | Test file uploaded and read back using the intended review account |

## What the passing Watchdog test does and does not prove

It proves the deployed Watchdog can read its KV binding, authenticate heartbeat requests, and return the seven-component registry. It does **not** prove any of those seven production services exists. No synthetic heartbeat is sent to make a component appear online.

## Production blockers

1. **Video worker:** no verified free GPU worker with a compatible video model is installed and running. Do not start paid compute or request a payment method.
2. **Generation engine:** model/runtime, VRAM suitability, throughput, output quality, and commercial-use rights still need evidence before a production job is accepted.
3. **QA providers:** visual and audio evaluators are not configured. Missing or uncertain QA evidence remains a blocker.
4. **Review storage:** Google Drive connection and read-back test are not verified.
5. **Publishing:** remains disabled until the owner reviews the completed season and explicitly approves release.

## Acceptance sequence

1. Connect a real no-cost GPU worker and pass CUDA + model-load preflight.
2. Generate one short, non-release test shot; retain prompt, seed/settings, model version, output, and logs.
3. Verify output quality, rights, watermark status, and resource use before scaling.
4. Connect visual and audio QA; prove evidence-backed decisions and the three-attempt repair ceiling.
5. Connect review storage and prove upload/read-back.
6. Only then consider a controlled pilot scene. Do not start all episodes or claim season readiness before the pilot passes.

## Non-negotiable release controls

- Target delivery: 1920×1080, 16:9; episode runtime 15–20 minutes.
- Unknown or missing QA evidence is REVIEW_REQUIRED and blocks progression.
- Maximum 3 total generation attempts per scene.
- No paid service, paid GPU, card verification, or billing activation without explicit owner approval.
- No YouTube upload before explicit owner approval after season review.
