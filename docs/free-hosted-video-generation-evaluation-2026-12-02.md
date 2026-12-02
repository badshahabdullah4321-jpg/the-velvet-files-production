# $0 Hosted Video Generation Evaluation — 2026-12-02

## Objective
Find a genuinely $0, no-card, no-rental, no-subscription route for the Velvet Files project (24 episodes, 15–20 minutes each, 1080p target). This document separates a free demo/test from production capacity. No provider is approved for full-season production until capacity, rights, output quality, and repeatability are proven.

## Hard constraints
- $0 spend only: no GPU rental, paid API, paid credits, subscription, card verification, or billing activation.
- No quota circumvention, multiple-account abuse, or fabricated worker heartbeats.
- No production claim from a short demo clip.
- Publishing remains disabled until owner approval.

## Current findings

### Hugging Face Spaces ZeroGPU
Official documentation: https://huggingface.co/docs/hub/main/spaces-zerogpu
- Existing ZeroGPU Spaces can be used free by authenticated users.
- Published free-account daily quota: 5 minutes of GPU time; unauthenticated: 2 minutes.
- GPU is shared/dynamically allocated (RTX Pro 6000 Blackwell; 48GB or 96GB allocation sizes described by the docs).
- This is useful for short compatibility experiments, not credible full-season rendering capacity.
- A free user can host up to two ZeroGPU Spaces subject to account-age/email/good-standing rules; hosting one's own Space does not remove daily quota.
- Decision: TEST-ONLY, NOT PRODUCTION CAPACITY.

### Agnes AI hosted video API
Public official model catalogue: https://github.com/AgnesAI-Labs/AgnesAI-Models
Public official limits reference: https://github.com/AgnesAI-Labs/AgnesAI-Models/blob/main/docs/TOKEN_PLAN_FAQ.md
- Catalogue documents an asynchronous video endpoint and a video model.
- Public reference states Free/default video access is limited to 1 actual executable request per minute (RPM).
- The documented 500 seconds/day video-duration quota belongs to paid Token Plan subscriptions (Starter/Plus/Pro), not the free/default tier.
- The public free/default reference does not establish a guaranteed daily free video-duration allowance, 1080p entitlement, permanent free access, or full-production capacity.
- API key/account availability and actual free entitlement must be confirmed in the account console before any request.
- Decision: NOT APPROVED for production; at most a no-cost account/entitlement verification and tiny test if the console explicitly confirms $0 access. Do not enter payment details or enable billing.

### BigModel.io / free model gateway
Official rate-limit documentation: https://bigmodel.io/docs/rate-limits
- Docs describe zero-priced/free-model calls at zero balance but subject to account RPM/rate limits and spend/balance controls.
- This is a general gateway policy, not proof that a suitable video-generation model is currently free or that it can render long clips.
- Decision: UNVERIFIED for video. Do not treat it as a free video engine until the exact model listing, price=$0, no-card access, quota, output duration/resolution, commercial terms, and endpoint are confirmed.

## Production scale reality
- 24 × 15 minutes = 360 minutes (6 hours) minimum final runtime.
- 24 × 20 minutes = 480 minutes (8 hours) maximum final runtime.
- A service offering a few minutes of GPU time per day, or a few short clips, is only a testing option.
- If a provider generates clips of 4–12 seconds, a 15-minute episode requires roughly 75–225 clips before retries, transitions, or discarded generations. Full project requires roughly 1,800–5,400 such clips.
- Clip-count estimates are planning arithmetic, not a guarantee of coherent cinematic continuity.

## Next steps (no user payment)
1. Continue searching for hosted services with explicit, repeatable $0 video-generation entitlements and no card requirement.
2. Reject any option where free access is a temporary promotion, unclear trial, paid credits, or requires payment details.
3. For each surviving provider, verify: exact video model, free duration quota, max clip length, resolution, queue/session limits, API access, commercial license, watermark, retention/privacy, and whether API access is permitted on free tier.
4. In parallel, prepare provider-neutral GitHub orchestration for prompt/job submission, polling, retries with hard caps, artifact validation, and local assembly. Keep credentials in user-managed secrets only; never commit keys.
5. Run one tiny test only after free entitlement and terms are confirmed. Record the actual result and cost as $0.
6. Mark GPU/video worker connected only after a real validated MP4 and accepted authenticated heartbeat.

## Status
- Full-season $0 video-generation provider: NOT FOUND / NOT VERIFIED.
- Hugging Face ZeroGPU: TEST-ONLY due 5 min/day free quota.
- Agnes AI: NOT APPROVED; free daily video-duration quota not established by public docs.
- BigModel.io video model: UNVERIFIED.
- GPU worker: NOT_CONNECTED.
- Next action: continue provider research and build provider-neutral orchestration without enabling any paid path.


### LoreMotion (new candidate — needs hands-on validation)
Website: https://loremotion.com/
Generator: https://loremotion.com/generate
- The service currently claims ad-supported free unlimited generations for LTX-Video 2.5 and MiniMax H3, with no signup for the first clip and a free account for further access.
- Its own page says outputs are 720p H.264 MP4, 3/5/8-second clips; MiniMax H3 is described as 480p up to 15 seconds or 720p up to 5 seconds. The site's claims are not independently verified.
- It claims no watermark and commercial use, but we have not independently reviewed binding terms, privacy/retention, account eligibility, or whether the claimed unlimited allowance is subject to fair-use throttling.
- This is the strongest newly identified $0 candidate for a manual short-scene test, but it is NOT yet approved for production. It does not natively deliver 15–20 minute episodes or 1080p masters.
- Before using any project character/secret story material, verify privacy and data retention. First test only a generic non-confidential prompt and inspect the downloaded file.
- A 15-minute episode would require 113–300 clips at 8–3 seconds each (before retries); 24 episodes would require roughly 2,700–7,200 clips. This is a large workload even if the free claim holds.

## Revised next test priority
1. LoreMotion generic 5–8 second 16:9 test (720p only); verify actual queue, export, watermark, audio, metadata, and repeatability.
2. Keep Hugging Face ZeroGPU as a separate model compatibility test only (5 GPU minutes/day).
3. Re-check Agnes and BigModel free entitlements in their live account consoles before API integration; public documentation alone does not establish a suitable production quota.
