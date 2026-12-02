# Gemini 3.8 Flash TTS — 14-character voice audition workflow

## Decision
Gemini 3.8 Flash TTS is the preferred dramatic audition candidate because it supports text-prompted custom voice design, reusable voice IDs, sample previews, and line-level acting direction. This is a candidate engine, not a Netflix-quality guarantee.

## Free-tier and privacy gate
- Google's Gemini Developer API pricing page lists Gemini 3.8 Flash TTS standard input and output as free of charge on the free tier. Rate limits are quota-controlled and may change; check AI Studio's current usage limits before a large run.
- Google's pricing page states free-tier content may be used to improve Google products. Audition dialogue is fictional project material, but do not submit private personal data, unreleased sensitive material, or real people's voice recordings.
- No billing account, paid tier, or card should be enabled for this project. If Google requires billing or paid access for this account, stop; do not upgrade.
- The free tier is for audition/testing only until commercial-use terms, privacy, and usage limits are reviewed for production.
- Gemini audio includes SynthID watermarking according to Google's model announcement. This is an imperceptible provenance watermark, not an audible logo; do not describe the output as watermark-free.
- No voice replication or real-person cloning is used. Each character is created from text-only fictional vocal directions.

## Implementation
- Script: `tools/generate_gemini_character_voice_auditions.py`
- Model: `gemini-3.8-flash-tts`
- Workflow: `.github/workflows/generate-gemini-character-voice-auditions.yml`
- For each of 14 characters the script creates a persistent prompted voice, saves Google's generated WAV voice-design preview, then synthesizes the character's directed audition line.
- Expected output: 28 WAV files (14 voice-design previews + 14 directed dialogue auditions), manifest CSV, README.
- Status values remain `GENERATED_NOT_REVIEWED_NOT_APPROVED`; user approval is mandatory.
- Workflow is manual-dispatch only and requires a GitHub Actions repository secret named `GEMINI_API_KEY`. No key is stored in source code.

## Required one-time connection
Create a Gemini API key in Google AI Studio and add it to the repository's Settings → Secrets and variables → Actions as `GEMINI_API_KEY`. Never paste the key into chat, source code, issues, or logs. Then run the workflow manually. If the user does not want to add a secret, the workflow cannot call Gemini automatically.

## Casting quality gate
Score each candidate against the project's 100-point rubric: naturalness 25, acting/subtext 20, character fit 15, dubbing rhythm 15, diction 10, cast distinctiveness 10, cleanliness 5. Minimum 85/100 and no critical issue. A generated WAV is not automatically a pass. Compare at matched loudness, test emotional continuity, and obtain explicit user approval for every final character voice.
