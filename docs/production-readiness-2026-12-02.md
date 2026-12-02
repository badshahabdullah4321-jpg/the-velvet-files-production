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

1. **Video worker:** the user-reported Colab attempt continued to exhaust system RAM after the notebook safety-guard update. Do not retry Wan 2.1. Official LTX-2.5 minimum requirements (32GB+ VRAM, 32GB RAM, 100GB storage) exclude typical free Colab T4 sessions. Older LTX-Video 2B FP8 remains unproven and requires more than the transformer weights alone. A no-download hardware preflight notebook is now committed at `gpu-worker/Velvet_Files_GPU_Resource_Preflight_No_Download.ipynb`; it must pass its conservative project gates before any model download. See `docs/gpu-engine-alternative-audit-2026-12-02.md`. The worker remains NOT_CONNECTED. Colab Free is temporary and GPU availability is not guaranteed.
2. **Generation engine:** the code path and official Apache-2.0 model selection are configured, but model load, actual render, VRAM/throughput, output quality, and end-to-end heartbeat have not yet been verified on the user's live GPU session. 1080p upscale and commercial production quality remain unapproved.
3. **QA providers:** visual and audio evaluators are not configured. Missing or uncertain QA evidence remains a blocker.
4. **Review storage:** Google Drive connection and read-back test are not verified.
5. **Publishing:** remains disabled until the owner reviews the completed season and explicitly approves release.

## Acceptance sequence

1. Do not rerun the Wan notebook. Run only the no-download resource preflight in a fresh Colab session; it does not download weights or send heartbeats.
2. If any safety gate fails, STOP. Do not download LTX weights. Reassess free compute options without bypassing quotas or billing.
3. If all gates pass, review the complete LTX 2B dependency footprint and license, then prepare a separately pinned model-load test.
4. Generate a short low-resolution test clip, verify MP4 metadata, and inspect visual output.
5. Confirm the authenticated Watchdog heartbeat arrives only after that successful render; only then mark GPU worker connected.
6. Verify visual quality, rights, watermark status, speed, and resource use before scaling; test 1080p finishing separately.
7. Connect visual/audio QA and prove evidence-backed decisions plus the three-attempt repair ceiling.
8. Connect review storage and prove upload/read-back. Only then consider a controlled pilot scene.

## Non-negotiable release controls

- Target delivery: 1920×1080, 16:9; episode runtime 15–20 minutes.
- Unknown or missing QA evidence is REVIEW_REQUIRED and blocks progression.
- Maximum 3 total generation attempts per scene.
- No paid service, paid GPU, card verification, or billing activation without explicit owner approval.
- No YouTube upload before explicit owner approval after season review.
