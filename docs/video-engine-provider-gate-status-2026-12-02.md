# 1080p Zero-Watermark Video Engine — Provider Gate Status
Date: 2026-12-02
Project: The Velvet Files

## Decision
PRODUCTION BLOCKED — no provider currently verified against every mandatory requirement.

Mandatory gates:
- 1920x1080, 16:9 output
- no watermark, logo, forced branding, or watermark-removal workaround
- $0 ongoing use, no card, no billing activation, no paid credits
- commercial-use rights for monetized YouTube
- access permitted in Cyprus/EU
- API or automatable workflow suitable for the production pipeline
- documented quota sufficient for the intended workload
- privacy and retention terms reviewed

## Official provider checks (2026-12-02)
1. Google Veo 3.1 API: official Gemini API pricing lists no free tier; 1080p Fast is priced at $0.12 per second. REJECT — paid.
2. LTX API: official pricing is per generated second; 1080p endpoints are paid and API credits must be purchased. REJECT — paid.
3. PixVerse: official help says watermark-free downloads are exclusive to subscribed members; otherwise videos contain watermarks. REJECT — watermark/subscription conflict.
4. LoreMotion: prior evaluation found advertised free access is limited to short 720p clips; zero watermark and commercial rights not verified. REJECT — resolution and rights/watermark gates fail.
5. Hugging Face ZeroGPU: prior evaluation found only 5 minutes/day free user GPU time. TEST ONLY — not production capacity.
6. Agnes AI: prior evaluation did not establish sufficient free daily duration or 1080p entitlement. REJECT — not verified.
7. MiniMax H3 via LoreMotion: prior evaluation identified community license restrictions excluding EU/UK/US/Korea. REJECT for Cyprus/EU unless separate written authorization is confirmed.

## Production capacity reality
The series requires 24 episodes × 15–20 minutes = 360–480 minutes (6–8 hours) of final video. Short-clip generation requires thousands of shots, retries, and QC. A tiny free trial or daily GPU allowance is not a credible full-season production allocation.

## Engineering work that can proceed without a provider
- Keep the provider-neutral adapter contract.
- Implement queue, job state, retries, asset manifest, storage layout, ffprobe technical checks, FFmpeg assembly, SHA-256 integrity, and fail-closed QC.
- Keep provider-specific credentials and calls isolated behind adapters.
- Use mock fixtures for CI only; label all mock results as SIMULATED.
- Never mark a clip as generated or visually passed from a mock.
- Missing provider, missing entitlement evidence, missing watermark scan, or missing creative QC => HOLD.
- Never upload confidential story bible/character references to an unapproved provider.
- Never enable billing, buy credits, rent GPU, or use watermark-removal workarounds.

## Next decision gate
Re-open provider evaluation only when a candidate's official documentation confirms every mandatory gate. Before connecting any provider, document its exact free quota, maximum clip duration, resolution, watermark policy, commercial license, EU availability, retention, and API access. Then perform one non-confidential test clip only after the entitlement is confirmed.

## Current status
- Provider: NONE APPROVED
- Production generation: NOT STARTED
- Engine integration: PROVIDER-NEUTRAL WORK CAN CONTINUE
- Final output quality: NOT YET VALIDATED
