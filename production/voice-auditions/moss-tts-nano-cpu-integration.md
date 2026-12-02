# MOSS-TTS-Nano CPU integration

Status: CODE PREPARED; BLOCKED ON APPROVED REFERENCE AUDIO; NOT CONNECTED TO A LIVE GENERATION RUN.

## Corrected technical scope
The official MOSS-TTS-Nano README documents ONNX CPU inference and voice cloning using `--prompt-audio-path`. It does not document the previously assumed English preset list (Ava, Bella, Adam, Nathan), nor a text-prompted 14-voice design feature. Those assumptions have been removed from the implementation.

Nano is a 0.1B multilingual speech model with CPU inference and long-text chunking support. Its documented voice cloning workflow requires a source/reference recording. It is not the 1.7B MOSS-VoiceGenerator, a separate model family member for text-prompted voice design.

## Intended use
- Use only approved fictional-character reference recordings.
- The generator expects exactly 14 rows in `production/voice-auditions/moss-reference-inputs.csv` with `character_id,reference_audio_path,dialogue_text`.
- All 14 reference audio files must exist before model dependencies or weights are downloaded.
- The ONNX CPU renderer clones from each supplied reference and produces a comparison audition. It does not create a new character voice from a text description alone.
- No real-person or actor imitation, public sample recordings, or unlicensed voice references.

## Workflow
- `.github/workflows/moss-nano-voice-auditions.yml`
- Manual dispatch only; no automatic push runs or unexpected model downloads.
- Preflight checks for all 14 approved reference audio files before installing/downloading model dependencies.
- Generates WAVs with ONNX Runtime CPU and runs technical WAV QC.
- GitHub Actions free-minute quotas apply. No paid service, card, billing, or paid compute is enabled.

## Current blocker
No approved 14-character reference WAVs are present in the repository. The workflow must remain blocked until they exist. This is not a successful live connection and no audition files have been generated.

## Approval gate
Every generated WAV remains `GENERATED_NOT_REVIEWED_NOT_APPROVED`. Technical QC cannot judge acting quality. User listening, commercial-rights review, and explicit approval are required before a voice can be used in episodes.

## Licensing
The upstream README says the repository follows the root LICENSE file and instructs users to treat it as unlicensed if that file is absent. Verify the current upstream LICENSE and both ONNX model repositories' terms at execution time; do not infer model-weight commercial rights from code alone.
