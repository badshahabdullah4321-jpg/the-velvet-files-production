# MOSS-TTS-Nano CPU audition integration

Status: INTEGRATION ADDED; RUN RESULT PENDING.

## Why this engine
- Official OpenMOSS implementation advertises a 100M-parameter TTS-Nano model with ONNX CPU inference and built-in voice presets.
- The upstream repository is Apache-2.0 licensed; the upstream README points to ONNX model weights on Hugging Face.
- No API key, card, billing, or paid hosted service is required by this workflow. GitHub Actions free-minute limits still apply.

## Honest scope
MOSS-TTS-Nano is not a text-prompted 14-voice designer. Its current built-in English presets are Ava, Bella, Adam, and Nathan. The smoke test generates the same fictional dialogue with these four presets to compare basic timbre and intelligibility. It cannot provide 14 individually designed character voices by itself.

The upstream project also has a separate 1.7B MOSS-VoiceGenerator for prompt-driven voice design, but that is a different, substantially larger model and is not included in this CPU test.

## Workflow
- `.github/workflows/moss-nano-voice-auditions.yml`
- Runs on push when the integration script/workflow changes, and can also be manually dispatched.
- Uses the upstream ONNX CPU inference entrypoint; no GPU and no API secret.
- Produces four WAVs plus a manifest as a GitHub Actions artifact.

## Approval gate
Generated files remain `GENERATED_NOT_REVIEWED_NOT_APPROVED`. No voice is assigned to a character or used in episode production until the user listens, licensing/terms are reviewed, and explicitly approves it.

## Risks / limits
- A successful workflow run proves only that the model generated WAV files on that runner; it does not prove Netflix-level acting, full-season throughput, or 14 unique voices.
- CPU runtime and model downloads may exceed runner time/memory limits. A failed run must be treated as a failed test, not silently retried on paid infrastructure.
- Do not use the upstream preset named Trump or clone/imitate any real person. The test deliberately uses only Ava, Bella, Adam, and Nathan.
- Check upstream model-weight and dependency terms before commercial production use; the code repository's Apache-2.0 license alone is not a blanket grant for every external asset.
