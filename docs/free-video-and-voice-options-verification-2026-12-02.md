# Free video and voice options — verification (2026-12-02)

## Decision summary

No service has yet been verified as capable of producing all 24 episodes (6–8 total finished hours) at the required quality, resolution, commercial-use terms, and $0 cost. Do not describe the series as production-ready.

## Video

### LoreMotion + LTX-2.5 — TEST CANDIDATE ONLY
- Provider's public site currently claims free ad-supported LTX 2.5 video, no card, no watermark, 720p MP4, with queues and variable availability: https://loremotion.com/
- These are provider claims, not independently tested results. The site gives differing duration/queue descriptions across pages.
- Do not use MiniMax H3 for this Cyprus/EU project unless written permission covers the territory: its published community license excludes the EU.
- LTX-2.x Community License must be checked against the exact model/version and current license before use. Current LTX model-card summary says free commercial/production use is conditional on the entity being below USD 10M annual revenue; the license text governs.
- Privacy warning: prompts/uploads are sent to the provider and downstream AI/safety services; generated clips may be deleted after 48 hours by default. Do not upload confidential plot, character reference photos, or scripts during a first test.
- A generic non-confidential LTX-2.5 test clip may be attempted only after the user confirms the service UI shows $0 and no card/payment. One short test is not proof of season-scale capacity.
- Output target is 1080p, while this service currently advertises 720p: it does not meet the locked final delivery target without a separately validated upscale pipeline. Upscaling does not create genuine native 1080p detail.

### Hugging Face ZeroGPU — NOT PRODUCTION CAPACITY
- Free-tier shared GPU quota is too small for season production (previously verified at about 5 minutes/day). Suitable only for a tiny technical experiment, not 24 episodes.

### Agnes AI — UNVERIFIED FOR PRODUCTION
- Public docs show request throttling, but the often-cited 500 seconds/day video duration belongs to paid Token Plan access, not proven free tier. Do not count it as a free production option.

### LTX Studio free plan — NOT APPROVED
- Pricing page lists $0 one-time credits and a personal-use license; business/marketing/paid use is excluded on the free tier. Not suitable for monetized series: https://website.ltx.studio/studio/pricing

## Voice

### Kokoro-82M — RESEARCH CANDIDATE
- The model card lists Apache-2.0 weights: https://huggingface.co/hexgrad/Kokoro-82M
- Apache-2.0 is commercially permissive, but each selected voice, dependency, runtime, hosted demo and redistributed package must be checked separately. Do not assume a hosted demo grants commercial use or unlimited free synthesis.
- No reliable, quota-backed free hosted endpoint for generating all dialogue has been verified. Local CPU inference may be technically possible on suitable hardware, but it has not been tested on the user's device/runtime.
- Voice consistency, pronunciation, emotional performance, and line-by-line output still require audition and human QC.

### Piper — NOT PRE-APPROVED
- Piper engine code is GPL-3.0-or-later; individual voice model rights depend on each voice's training data/creator and model card. The Piper project itself does not grant commercial rights to every voice. Only approve a specific voice after its own license and provenance are recorded: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md

## No-go rules
- No payment, credit purchase, card verification, or subscription.
- No multi-account quota evasion.
- No provider approved until actual output is generated, inspected, and rights evidence is stored.
- A provider's claim of "unlimited" is not a capacity guarantee.
- Do not send project-confidential material to third-party services without a privacy review.

## Current outcome
- Video: LoreMotion/LTX-2.5 is the only low-cost browser candidate worth a controlled generic test, but advertised 720p is below our 1080p target and production capacity is unproven.
- Voice: Kokoro is the strongest open-weight research candidate, not yet a hosted free production service.
- Actual video/audio generation and quality review: NOT DONE.
