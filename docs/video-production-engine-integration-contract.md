# Video Production Engine — Integration Contract

**Status: PROVIDER-NEUTRAL ORCHESTRATION SPECIFIED; NO VIDEO PROVIDER CONNECTED.**

## Hard constraints
- $0 only. No paid GPU, subscription, API credits, card verification, or billing activation.
- Delivery target remains 1920×1080, 16:9, H.264 MP4; each episode 900–1200 seconds.
- No account/quota circumvention and no fabricated worker heartbeats.
- A short test is not evidence of full-season capacity.
- A scene cannot move forward without evidence-backed QC PASS. Unknown means HOLD.
- Maximum 3 total generation attempts per scene (initial render + 2 repairs).
- Episode/season release always requires the owner's explicit approval.

## Provider adapter contract
A future provider adapter must implement these stages without exposing provider credentials in code:
1. **Preflight:** verify the selected model, free entitlement, API access on free tier, EU eligibility, commercial rights, no watermark, retention/privacy, and exact quota.
2. **Submit:** accept a scene job and return a provider job ID. Store only opaque IDs and metadata; secrets stay in GitHub Actions secrets or a user-controlled secret store.
3. **Poll:** return queued/running/succeeded/failed. Polling has a bounded timeout; never spin indefinitely.
4. **Fetch:** download the returned MP4 to a per-job artifact directory; reject missing/zero-byte files and unexpected content types.
5. **Technical QC:** use ffprobe to inspect container, streams, dimensions, aspect ratio, duration and audio/video alignment.
6. **Creative QC:** run configured face/reference, expression, voice identity, lip-sync, prop and scene-continuity adapters. Missing adapters/evidence must HOLD, never PASS.
7. **Repair:** retry only the failed scene with a targeted repair instruction. Stop after 3 total attempts; then human hold.

## Provider admission gate
Use `tools/validate_video_provider_profile.py` against a provider profile before writing an adapter. It fails closed unless all of these are evidenced: $0 free entitlement, no card, API access on free tier, commercial use, EU use, no watermark, privacy and retention review, documented quota, 1080p output, model/terms/license URLs and official evidence source.

The validator only authorizes a controlled test. It never approves production scale.

## Current candidate decisions
- **LoreMotion / LTX-2.5:** manual generic-scene test candidate only; current published free output is 720p and short clips, so it fails the project's 1080p automated API admission gate. Do not upload story bible, character references, real-person photos or unreleased scripts for a generic test.
- **MiniMax H3:** excluded for Cyprus/EU use under the currently documented license territory.
- **Hugging Face ZeroGPU:** test-only due its small free daily GPU allowance.
- **Agnes AI / BigModel:** no verified free production video quota and suitable 1080p API entitlement; not admitted.
- No provider currently qualifies for automated production integration.

## Existing pipeline components
- `tools/run_clip_qc.py` invokes configured detector adapters and fails closed.
- `tools/qc_director.py` requires face, voice, expression, lip-sync, prop, scene and technical evidence.
- `tools/inspect_episode_media.py` checks final MP4 technical properties and audio/video duration alignment.
- `tools/build_ffmpeg_concat_manifest.py` prepares a deterministic edit list; it does not render.
- Cloudflare Watchdog is monitoring only. A component becomes online only after a real validated worker heartbeat.

## Acceptance evidence required to mark connected
- A no-cost provider account/API entitlement confirmed in its live console and official terms.
- A generic non-confidential test prompt successfully submitted and a real MP4 returned.
- MP4 metadata and visual output inspected; no watermark; model license and commercial use checked.
- At least 3 repeatable test generations, actual queue/render time and quota recorded.
- Worker reports an authenticated heartbeat only after these checks.
- Visual/audio/continuity QC adapters produce evidence; repair ceiling is tested.
- A full 1080p test master passes technical QC before pilot-scene production.

**Current result:** NOT_CONNECTED / NO_PROVIDER_APPROVED / NO_EPISODE_PRODUCTION.
