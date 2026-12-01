# THE LAST VAULT — Production System

Private production repository for a planned AI-assisted cinematic series.

## Locked production requirements
- 3 seasons, 8 episodes per season (24 episodes total).
- Each episode target: 15–20 minutes.
- Current delivery target: 1920×1080 (1080p), 16:9.
- Episodes within each season must maintain story continuity.
- Character identity, wardrobe, voice, props, and locations must remain consistent.
- Creative target: polished, live-action-style cinematic storytelling. Do not label output production-ready unless it passes the quality gates.
- Season review and explicit owner approval are required before any YouTube publishing.
- A season teaser is created only after all 8 episodes of that season pass final QA.

## Production pipeline
1. SCENE_GENERATION — create scene assets and retain generation metadata.
2. VISUAL_QA — assess identity, appearance, action, continuity, and visual defects.
3. AUDIO_QA — assess dialogue, voice consistency, intelligibility, timing, and sync.
4. REPAIR_LOOP — retry only failed assets, with a maximum of 3 total attempts per scene.
5. FINAL_MASTER_QA — validate the assembled episode and block release on any unresolved failure.

## Safety rules
- Never commit API keys, passwords, access tokens, webhook URLs, or other credentials.
- Do not start paid services, paid GPU instances, or workflows that can incur charges.
- Do not publish to YouTube automatically. Publishing requires explicit owner approval.
- Do not claim a tool, GPU worker, storage destination, or workflow is operational until tested.
- Unknown or ambiguous QA results are failures, not passes.
- Preserve failed outputs and logs for diagnosis; do not silently overwrite them.

## Current implementation status
- Repository is private.
- n8n ↔ GitHub credential: user confirmed repository data is visible in n8n.
- Cloudflare Watchdog: deployed; live `/health` and `/status` checks pass; monitoring is active.
- Production workers: all seven components currently report `not_connected`; see [Production readiness](docs/production-readiness-2026-12-02.md).
- Free GPU render runner: GitHub now contains a one-shot Colab notebook using the official Wan 2.1 T2V-1.3B Diffusers model (Apache-2.0). It is configured but **not yet executed or connected**; see [Wan 2.1 GPU render notebook](gpu-worker/Velvet_Files_Wan21_Free_GPU_Render.ipynb).
- Generation endpoint / active worker: not connected. The notebook requires a real Colab GPU session and a successful generated MP4 before it reports an authenticated heartbeat.
- Google Drive delivery: not yet verified.
- YouTube publishing: disabled pending owner approval.

See [Production architecture](docs/architecture.md) and [Quality gates](docs/quality-gates.md).
