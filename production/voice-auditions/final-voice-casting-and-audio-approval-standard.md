# Final Voice Casting & Audio Approval Standard
## The Velvet Files | Version 1.0 | 2026-12-02

**Decision status: HOLD — NO FINAL VOICE OR AUDIO APPROVED.**

The user's required sound is a premium, natural, professionally dubbed drama performance: as close as practical to original live-action dialogue, with the polish and emotional credibility of a high-end streaming-series dub. This is a quality target, not a claim of Netflix affiliation or guaranteed equivalence.

## Non-negotiable sound target
- Natural human-like delivery; no obvious synthetic cadence, metallic timbre, robotic phrasing, or repetitive intonation.
- Studio-quality clean dialogue: no hiss, clipping, pumping, room echo, digital warble, glitches, or watermark.
- Emotion must feel acted, not merely read: controlled subtext, believable pauses, breaths, emphasis, reactions, and emotional transitions.
- Consistent character identity across scenes, sessions, and emotional states.
- Clear, intelligible English with stable pronunciation, accent, age impression, and vocal texture.
- Proper dubbing performance: dialogue rhythm and line timing should feel synchronized to the scene; no rushed words, unnatural gaps, or flat narration.
- Fourteen voices must be individually recognizable and not sound like minor pitch-shifted copies of one another.
- Preserve the locked character voice directions in the audition pack; do not change character designs or personality to fit a provider's default voices.

## Casting and approval process
1. Generate at least two genuinely distinct candidate performances per character using the exact same audition text and direction.
2. Use the same playback loudness and comparable audio format for fair A/B review.
3. Blind-review naturalness, emotional truth, diction, character fit, uniqueness, consistency, artefacts, and scene timing.
4. Run a continuity test: the selected candidate must deliver neutral dialogue, anger, fear, grief, and restrained warmth without losing the same character identity.
5. Verify provider terms, commercial rights, territory, consent, attribution, watermark and usage limits before production use.
6. Only after the user listens to the actual audition and explicitly approves it may the entry be marked FINAL_APPROVED.
7. Keep rejected candidates and review notes for traceability; never silently substitute a voice after approval.

## Scoring rubric (100 points)
- Naturalness / human believability: 25
- Emotional acting and subtext: 20
- Character fit: 15
- Dubbing rhythm / scene timing: 15
- Diction and intelligibility: 10
- Character distinctiveness within the 14-voice cast: 10
- Recording cleanliness / artefact-free output: 5

**Pass threshold:** 85/100, with no critical failure in licensing, consent, intelligibility, or synthetic artefacts. A high score does not override user approval.

## Engine decision (2026-12-02)
- **Primary dramatic audition candidate: Gemini 3.8 Flash TTS.** It supports text-prompted custom voice design, reusable voice IDs, sample previews, and line-level acting direction. The manual GitHub workflow is `generate-gemini-character-voice-auditions.yml`; it requires the user to add `GEMINI_API_KEY` as an Actions secret before running.
- Google's Gemini Developer API pricing page lists standard Gemini 3.8 Flash TTS input/output as free of charge on the free tier. Rate limits apply and can change. Free-tier content may be used to improve Google products; use only fictional audition material and no private personal data. Do not enable billing or a paid tier.
- Google states Gemini-generated audio carries an imperceptible SynthID watermark. Do not claim the output is watermark-free.
- **MOSS-TTS-Nano ONNX CPU:** add as a free, no-key comparison candidate. The integration workflow tests four official English presets (Ava, Bella, Adam, Nathan) using identical fictional dialogue. This is only a smoke test: Nano does not produce 14 bespoke voice designs, and the presets must not be assigned to characters automatically. The upstream implementation is Apache-2.0; verify model-weight and dependency terms separately before monetized production. No WAVs are considered generated until the workflow artifact exists and passes audio validation.
- **Qwen3-TTS VoiceDesign 1.7B:** retain as secondary/backup candidate; CPU workflow remains unverified.
- **Kokoro-82M:** retain only as a lightweight baseline for pronunciation/placeholder tests; not accepted as final dramatic casting engine.
- **Chatterbox:** do not make it the production dependency. Its upstream repository states that it was retired in August 2026 and is no longer maintained.
- Gemini free-tier access and commercial production suitability must be checked before episode recording. Free-tier audition use does not automatically clear all production rights, privacy, quota, or YouTube policy checks.

## Current evidence
- Audition scripts and written voice directions: 14/14 prepared.
- Actual audition audio files: 0/14.
- Candidate comparisons completed: 0/14.
- Commercial-use rights verified for a chosen voice provider: 0.
- Final voices selected: 0/14.
- User-approved final audio: 0/14.

**Reason for HOLD:** There are no actual candidate audio files available to listen to or compare, and no connected generation source with verified free production rights has been established. It would be dishonest to select or approve unheard audio. No paid service, card, billing, voice clone of a real actor, or unverified licence may be used.

## Release gate
The voice registry must remain NOT_GENERATED / NOT_SELECTED / NOT_USER_APPROVED until each actual audition is produced, reviewed, rights-checked, and explicitly approved by the user. No episode dialogue may be treated as final voice audio before that gate passes.
