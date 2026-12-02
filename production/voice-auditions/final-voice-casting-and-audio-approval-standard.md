# Final Voice Casting & Audio Approval Standard
## The Velvet Files | Version 1.1 | 2026-12-02

**Decision status: HOLD — NO FINAL VOICE OR AUDIO APPROVED.**

The target is natural, emotionally credible, professionally dubbed drama dialogue with stable character identities. This is a quality target, not a guarantee of Netflix equivalence.

## Non-negotiable sound target
- Human-like delivery without obvious synthetic cadence, metallic timbre, robotic phrasing, or repetitive intonation.
- Clean dialogue without hiss, clipping, pumping, room echo, digital warble, glitches, or unapproved watermarking.
- Emotion must feel acted: believable pauses, breaths, emphasis, subtext, and transitions.
- Consistent identity across scenes, sessions, and emotional states.
- Clear diction, stable pronunciation/accent, and scene-appropriate timing.
- Fourteen voices must be individually recognizable, not minor pitch-shifted copies.

## Casting and approval process
1. Generate at least two genuinely distinct candidate performances per character using identical audition text and direction.
2. Normalize playback loudness and format for fair A/B review.
3. Blind-review naturalness, emotional truth, diction, character fit, uniqueness, consistency, artefacts, and timing.
4. Test neutral, anger, fear, grief, and restrained warmth without losing identity.
5. Verify provider terms, commercial rights, consent, attribution, watermark and usage limits.
6. Only after the user listens and explicitly approves may an entry become FINAL_APPROVED.
7. Preserve rejected candidates and review notes.

## Scoring rubric (100 points)
- Naturalness / human believability: 25
- Emotional acting and subtext: 20
- Character fit: 15
- Dubbing rhythm / scene timing: 15
- Diction and intelligibility: 10
- Character distinctiveness: 10
- Recording cleanliness: 5

Pass threshold: 85/100, with no critical licensing, consent, intelligibility, or artefact failure. A high score never overrides user approval.

## Engine status
- **Gemini 3.8 Flash TTS:** primary dramatic audition candidate; workflow requires the user to add GEMINI_API_KEY as a GitHub Actions secret. No key is present in chat, and no audio generation has been confirmed. Google free-tier quotas and data-use terms apply; generated audio includes imperceptible SynthID watermarking.
- **MOSS-TTS-Nano ONNX CPU:** secondary voice-reference renderer only. Official documentation supports voice cloning from `--prompt-audio-path`, not text-only character voice design. It requires 14 approved reference WAVs, which are not currently present. Workflow is manual-only and blocked at preflight until those files exist. See `moss-tts-nano-cpu-integration.md`.
- **MOSS-VoiceGenerator 1.7B:** separate model; not integrated or resource-verified.
- **Qwen3-TTS VoiceDesign 1.7B:** backup candidate; CPU workflow remains unverified.
- **Kokoro-82M:** lightweight pronunciation/placeholder baseline only; not accepted as final dramatic casting engine.
- **Chatterbox:** retired from production dependency.

## Current evidence
- Audition scripts and written voice directions: 14/14 prepared.
- Actual audition audio files: 0/14.
- Candidate comparisons completed: 0/14.
- Commercial-use rights verified for a chosen provider: 0.
- Final voices selected: 0/14.
- User-approved final audio: 0/14.

## Release gate
Registry stays NOT_GENERATED / NOT_SELECTED / NOT_USER_APPROVED until each actual audition is produced, reviewed, rights-checked, and explicitly approved. No episode dialogue may be treated as final voice audio before that gate passes.
