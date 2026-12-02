# Production Readiness — 2026-12-02

This file records verified state only. A passing control-plane test is not evidence that video production workers are installed or running.

## Verified today

- Cloudflare Watchdog `/health`: HTTP 200; service online; KV heartbeat storage and bearer-token configuration detected.
- Cloudflare Watchdog `/status`: HTTP 200; monitoring active; all 7 registered components returned.
- GitHub Actions Watchdog integration check: PASS.
- Watchdog unit tests: 6 passed, 0 failed.
- Heartbeat freshness rule: 1,200 seconds; recommended reporting interval: 900 seconds.
- Colab no-download resource preflight: **STOP**. Reported system RAM total 12.67 GiB; available RAM 11.53 GiB; free disk 107.62 GiB; NVIDIA GPU not detected; VRAM unavailable. Project gates failed for GPU detection, >=12 GiB VRAM, and >=16 GiB available RAM; disk gate (>=20 GiB) passed.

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

1. **Video worker:** the user-reported Colab attempt continued to exhaust system RAM after the notebook safety-guard update. Do not retry Wan 2.1. The latest no-download preflight found no NVIDIA GPU, 11.53 GiB available system RAM (below the project's 16 GiB gate), and 107.62 GiB free disk. Decision: `STOP_NO_MODEL_DOWNLOAD`. Do not download LTX weights or rerun a video-generation notebook in this runtime. A new/fresh runtime with an actually detected GPU and all conservative gates passing would be required before model-load review. Official LTX-2.5 minimum requirements (32GB+ VRAM, 32GB RAM, 100GB storage) exclude typical free Colab T4 sessions. Older LTX-Video 2B FP8 remains unproven and requires more than the transformer weights alone. See `docs/gpu-engine-alternative-audit-2026-12-02.md`. The worker remains NOT_CONNECTED. Colab Free is temporary and GPU availability is not guaranteed.
2. **Generation engine:** model load, actual render, VRAM/throughput, output quality, and end-to-end heartbeat have not been verified on the user's live GPU session. 1080p upscale and commercial production quality remain unapproved.
3. **QA providers:** visual and audio evaluators are not configured. Missing or uncertain QA evidence remains a blocker.
4. **Review storage:** Google Drive connection and read-back test are not verified.
5. **Publishing:** remains disabled until the owner reviews the completed season and explicitly approves release.

## Acceptance sequence

1. Do not rerun the Wan notebook. The latest no-download preflight failed: no GPU detected and available RAM below the project gate. Do not download weights or run model-generation code in this runtime.
2. Reassess genuinely free compute options without bypassing quotas or billing. Only consider a fresh runtime after a hardware-only preflight confirms a detected GPU and all project gates.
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


## $0 hosted video provider evaluation — 2026-12-02

A separate provider evaluation was committed at `docs/free-hosted-video-generation-evaluation-2026-12-02.md`.

- Hugging Face ZeroGPU: official free-account quota is 5 minutes of GPU time per day. Suitable only for a tiny compatibility experiment, not full-season production.
- Agnes AI: public docs list 1 actual free/default video request per minute, but the documented 500 seconds/day video quota belongs to paid Token Plan tiers. A guaranteed free daily video-duration quota is not established; therefore not approved for production.
- BigModel.io: general docs describe rate-limited zero-priced model calls at zero balance, but do not prove a specific suitable video model is free or production-capable.
- No verified $0 provider currently meets the 6–8 hour final runtime target. No paid path is enabled or recommended.
- Continue provider-neutral orchestration and exact free-entitlement/licensing research. Do not mark the video worker connected until a real validated MP4 and authenticated heartbeat are observed.


## New $0 candidate identified — LoreMotion (not yet verified)

- LoreMotion's own site currently claims ad-supported unlimited free generations on LTX-Video 2.5 / MiniMax H3, with 720p 3–8 second clips, no watermark, and commercial use. These are provider claims, not yet independently verified.
- This is now the first manual generic-scene test candidate. It is not a production approval: no 1080p output, no 15–20 minute episode output, and privacy/retention/fair-use details still require review.
- Do not upload confidential story/character material until privacy and retention are checked. Test with a generic non-confidential prompt first.
- Evaluation details: `docs/free-hosted-video-generation-evaluation-2026-12-02.md`.


## LoreMotion legal/privacy review — 2026-12-02

- Reviewed LoreMotion Terms and Privacy Policy. The service says free models are available to EU users aged 16+; do not assume eligibility if age is unknown.
- The provider says prompts/uploads are sent to its AI and safety providers, are not used to train models, and generated clips are deleted after 48 hours by default (subject to backups/legal/safety exceptions). Terms grant the service a limited operational license to process submitted content.
- LoreMotion's Terms say generated outputs are owned by the user as between the user and LoreMotion, but underlying model terms also apply and the user remains responsible for commercial use and third-party rights.
- Important EU restriction: MiniMax H3's official model license excludes the EU, UK, US, and South Korea. For a Cyprus-based workflow, do not use H3 absent separate written authorization. The proposed first test is LTX-2.5 only.
- LTX-2.5 model card states commercial/production use is free under the LTX-2.x Community License for entities under USD 10M annual revenue; entities above that threshold require a paid commercial agreement. The full license governs.
- Added safe generic-prompt checklist at `docs/loremotion-safe-test-plan-2026-12-02.md`. No project IP, character references, real-person photos, or confidential scripts should be uploaded for the test.
- No LoreMotion render has yet been independently completed or inspected. Candidate remains UNTESTED; full production remains NOT ESTABLISHED.


## Additional verification updates — 2026-12-02

- Final episode media inspector now compares each audio stream's duration against the video duration; differences greater than one second fail. If stream duration is unavailable, the report warns and requires manual alignment review.
- Added unit tests for audio/video duration mismatch and unavailable audio duration. These changes are committed, but the latest CI result has not yet been confirmed.
- MOSS-TTS-Nano integration was corrected against the official upstream documentation: its documented Nano path clones from a supplied reference recording. It is not the previously assumed text-prompted four-voice preset engine. The workflow is manual-only and blocks before model download unless 14 approved reference WAVs exist.
- No MOSS audition WAVs, 14-character portraits/expression sheets, final voices, production video worker, or completed episode masters are currently verified.
- The n8n workflow JSONs remain inactive drafts; the external generation and QA endpoints are not connected. The Watchdog's online status does not mean production workers are online.


## Latest operational correction — 2026-12-02 (supersedes earlier live-ready note above)

A later independent GitHub Actions live probe found that the current deployed Watchdog is **not configured for heartbeat monitoring**:

- `/health`: HTTP 200, `status=online`, but `monitoring=pending-configuration` and `heartbeat_storage=not-configured`.
- `/status`: HTTP 503, `monitoring=not-configured`.
- The Worker reports the required KV binding `WATCHDOG_KV` is missing. Although the heartbeat auth secret is configured, this alone is insufficient.
- All seven production components are reported `not_connected`; no synthetic heartbeat is used to disguise this.
- GitHub Actions Watchdog integration check therefore FAILS, correctly. The recovery workflow previously appeared green while `WATCHDOG_HEALTH_URL` was absent; that false-green path has now been changed to fail visibly.
- The latest CPU-only Kokoro smoke attempt reached real model loading but failed in the adapter because Kokoro 0.9.4 yields a `KPipeline.Result` object, not a tuple/list. A compatibility fix and regression test have now been committed to the GitLab renderer project; the new pipeline is pending verification.
- A GitLab FFmpeg synthetic render smoke test and unit tests passed in the prior pipeline, but no real episode media exists.

This correction supersedes the earlier statement in this file that the deployed Watchdog heartbeat monitoring was active. Do not mark the Watchdog or any production component connected until the live checks and authenticated heartbeats pass.


## Cloudflare integration update — 2026-12-02 (latest verified state)

The Cloudflare account connector is now authenticated and the Watchdog Worker `velvet-watchdog` was configured directly through the Cloudflare API:

- Existing KV namespace `velvet-watchdog-heartbeats` is bound as `WATCHDOG_KV` (namespace id is kept in account configuration; do not copy it into public documentation).
- Existing secret binding `WATCHDOG_INGEST_TOKEN` was preserved. The Worker settings and secret-binding list both confirm it remains configured.
- Cloudflare created a new 100% deployment after the binding update.
- Public live check: `/health` returns `status=online`, `monitoring=ready-for-heartbeats`, storage configured and auth configured.
- Public `/status` returns `monitoring=active`, but all seven production components remain `not_connected` because no authenticated component heartbeats have been sent yet. Do not mark GPU/video, scene generation, visual QA, audio QA, repair loop, final master QA, or review storage connected based on the Watchdog being online.
- GitHub Actions Watchdog health-recovery run `46806270736` succeeded using the verified public health URL. Redeploy steps were correctly skipped because the service was already healthy; this is a health-check pass, not a restart test.
- The workflow now has a built-in fallback for the public health URL and the known account ID. Actual automatic redeploy after a future outage still requires the repository Actions secret `CLOUDFLARE_API_TOKEN` with Workers Scripts write permission. Never put this token in chat. The health URL and account ID no longer need to be manually configured as secrets.

This supersedes the earlier KV-missing / pending-configuration status above. The Cloudflare Watchdog itself is now ready; production component heartbeats and the API-token-backed automatic redeploy remain incomplete.


## Cloudflare recovery implementation — 2026-12-02 (latest)

- Fixed the source-of-truth deployment config: `watchdog/wrangler.jsonc` now explicitly declares the existing KV namespace as `WATCHDOG_KV`. This prevents a future Wrangler deploy from silently dropping the heartbeat binding.
- Created a narrowly scoped Cloudflare account API token with **Individual Workers Editor** access to only the existing `velvet-watchdog` Worker. Stored it as the Worker secret `CF_API_TOKEN`; the token value is not in GitHub, source code, or this document.
- Added `POST /recover` to the Worker. It verifies the signature and claims of a GitHub Actions OIDC JWT, and accepts only this repository, the `main` branch, and this exact watchdog workflow. It then redeploys the currently active Worker version through the Cloudflare API. A five-minute KV rate limit prevents repeated recovery calls.
- Updated `.github/workflows/watchdog-restart.yml` to request GitHub OIDC identity (`id-token: write`) and call the Worker recovery endpoint only when the health check fails. The workflow no longer requires a `CLOUDFLARE_API_TOKEN` GitHub Actions secret.
- Live `/health` check returns online, heartbeat monitoring ready, and automatic recovery configured. Worker settings confirm the KV binding and both secret bindings exist.
- GitHub Actions run `46806854142`: health-check step passed; recovery was correctly skipped because the service was healthy. The OIDC recovery branch has not yet been end-to-end exercised during a controlled recovery test.
- Live `/status` still reports all seven production components as `not_connected`. No fake heartbeats were written: GPU/video, scene generation, visual QA, audio QA, repair loop, final-master QA, and review storage need their real services/pipelines to report authenticated heartbeats before they can be marked connected.
