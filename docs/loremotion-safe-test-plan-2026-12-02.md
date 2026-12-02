# LoreMotion Safe Test Plan — 2026-12-02

## Decision before testing
LoreMotion is a candidate for a small, non-confidential LTX-2.5 test only. Do not use MiniMax H3 for this project while the user is in Cyprus / the EU: the official MiniMax H3 Community License explicitly excludes the European Union, United Kingdom, United States, and Republic of Korea from its Applicable Territory.

## What LoreMotion currently claims
- Free, ad-supported LTX-2.5 and MiniMax H3 generation, no credit card, no watermark.
- LTX-2.5 free clips are described as 720p; length is capacity-dependent (site currently says up to 10 seconds when capacity allows).
- The site says free videos expire after 48 hours by default.
- The service may show an ad before rendering and uses a queue; no uptime, queue-time, or model availability guarantee is made in its Terms.
- Do not assume the provider's "unlimited" marketing means unlimited throughput or production-grade service.

## Legal / privacy gate
- LoreMotion Terms (updated 2026-10-29): user keeps rights in inputs; grants LoreMotion a worldwide, non-exclusive, royalty-free license to host/store/process/transmit submitted content and send it to AI/safety providers as needed. Outputs are owned by the user as between the user and LoreMotion, but underlying model terms also apply. Users are responsible for rights and commercial use.
- LoreMotion Privacy Policy says prompts/uploads go to AI providers and safety checks, are not used to train models, and generated videos are deleted after 48 hours by default (backups/safety/legal exceptions may apply).
- LoreMotion Terms require users to be at least 16 in the EU/UK to use free models.
- Do not upload real-person photos, voice samples, private story bible, unreleased scripts, or proprietary character reference sheets during the test.
- The LoreMotion site's commercial-use/no-watermark statement is a provider claim; retain model license and Terms snapshots before monetized production.

## Model-license regional restriction
- MiniMax H3's official Community License defines the Applicable Territory as worldwide excluding the EU, UK, US, and South Korea. Do NOT select H3 for a Cyprus/EU production workflow unless a separate written authorization clearly covers the user and intended use.
- LTX-2.5 official model card says commercial and production use is free under the LTX-2.x Community License for entities under USD 10M annual revenue; entities above that threshold require a paid commercial agreement. The complete binding license still governs.
- For the first test, select LTX-2.5 only.

## Generic non-confidential test prompt
"16:9 cinematic establishing shot of an empty modern European city street at blue hour after rain, wet asphalt reflecting soft streetlights, a single anonymous adult silhouette walking away in the far distance, realistic live-action cinematography, natural lens perspective, restrained thriller atmosphere, subtle camera dolly forward, believable physics, no readable signs, no logos, no text, no celebrity likeness, no dialogue."

This prompt deliberately avoids Velvet Files plot, named characters, reference photos, and confidential assets.

## Manual test acceptance checklist
- [ ] User confirms they meet the service's minimum age for EU users (16+) before using it.
- [ ] Choose LTX-2.5 only; do not choose H3.
- [ ] Confirm the UI shows free/$0 and no card/payment details are requested.
- [ ] Confirm the requested output is 16:9 and note actual duration/resolution.
- [ ] Generate only one generic clip; do not create an account or upload project assets unless the user chooses to.
- [ ] Download the MP4 before the 48-hour retention window.
- [ ] Inspect for watermark, audio, artifacts, prompt adherence, and motion quality.
- [ ] Verify file with ffprobe / media player when a file is available.
- [ ] Record queue wait, actual render time, actual resolution, clip duration, and whether any paywall/credit prompt appeared.
- [ ] Do not send a GPU heartbeat: this is a third-party hosted service, not our own GPU worker.

## Production suitability
A successful short clip proves only that one hosted generation worked. It does NOT prove:
- continuous or guaranteed unlimited access;
- 1080p generation (free LTX is described as 720p);
- stable character identity across hundreds of clips;
- reliable long-form story continuity;
- production throughput for 24 episodes (6–8 hours of final runtime);
- commercial suitability beyond the exact model and provider terms.

## Current status
- LoreMotion: candidate, not yet tested by project owner.
- First model to test: LTX-2.5 only.
- MiniMax H3: excluded for EU use under the currently published model license.
- Full-season production readiness: NOT ESTABLISHED.
