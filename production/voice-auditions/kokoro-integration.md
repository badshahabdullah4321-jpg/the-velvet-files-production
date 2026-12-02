# Kokoro voice audition integration

## Purpose
Generate first-pass synthetic auditions for all 14 registered characters using the open-weight Kokoro-82M TTS model. The workflow is manually triggered and uploads WAV files as a GitHub Actions artifact.

## Rights and constraints
- Kokoro-82M model weights are published under Apache-2.0: https://huggingface.co/hexgrad/Kokoro-82M
- Upstream inference library: https://github.com/hexgrad/kokoro
- This is a self-hosted-on-GitHub-runner workflow; it does not call a paid TTS API and needs no API key.
- GitHub Actions usage is still subject to the repository/account's included minutes and usage limits. No unlimited compute is promised.
- Only stock model voices are used; no real-person voice cloning or named-actor imitation.
- Generated audio is audition material only. No voice is approved automatically.
- Before any commercial release, retain model/license notices and re-check the upstream model, dependency, and GitHub terms in force at release time.

## Run
GitHub > Actions > Generate 14 voice auditions (Kokoro) > Run workflow.
The workflow creates 14 WAV files, a CSV manifest, and a README in the artifact `velvet-files-14-kokoro-voice-auditions`.

## Quality caveat
Kokoro is a lightweight open model and may be useful for screening distinct voice timbres, but its emotional acting, dramatic range, and dubbing realism are not guaranteed to meet the project's final cinematic standard. The files must be listened to and scored; user approval remains mandatory.


## Dramatic delivery tuning
See [Kokoro dramatic delivery tuning profile](kokoro-dramatic-delivery-tuning-profile.md) for a controlled 0.90/0.93/0.95 speed comparison protocol, spoken-performance text guidance, blind review scorecard, and the limitations of voice blending. The current generator remains fixed at speed 0.96; the tuning sweep is documented but has not yet been implemented or run.
