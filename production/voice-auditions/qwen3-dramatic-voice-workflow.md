# Dramatic voice casting — Qwen3-TTS evaluation path

## Why this replaces Kokoro as the primary audition candidate
Kokoro remains a lightweight pronunciation/placeholder baseline. The project needs character-specific timbre and natural-language performance direction, not merely clean read-aloud. Qwen3-TTS VoiceDesign accepts a written voice description and acting direction for each line. Its official repository documents voice design, voice cloning, natural-language voice control, and a 10-language model family.

## Licence and technical fit
- Official project: https://github.com/QwenLM/Qwen3-TTS
- VoiceDesign checkpoint: https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign
- Official project and checkpoint list Apache-2.0. Preserve licence notices and re-check the exact checkpoint/dependencies at release.
- The 1.7B VoiceDesign checkpoint is significantly heavier than Kokoro. This workflow attempts CPU inference on a GitHub-hosted runner. It may be slow or fail due to RAM/runtime limits; no successful run is claimed until an artifact exists.
- GitHub Actions minutes and artifact retention remain subject to the account's plan and limits. This is not unlimited compute.
- No real actor voice or third-party reference audio is used. Each of the 14 voices is described from the approved character voice bible.
- One generated line per character is a screening sample, not proof of long-form consistency or cinematic dubbing quality.

## Workflow
GitHub Actions → Generate 14 dramatic voice auditions (Qwen3-TTS) → Run workflow.
Expected artifact: `velvet-files-14-qwen3-dramatic-auditions`, containing 14 WAV files and a manifest.

## Production-quality process
1. Screen the 14 distinct designed voices for naturalness, intelligibility, acting, accent fit, and cast separation.
2. Reject synthetic cadence, metallic timbre, wrong age/register, unstable pronunciation, clipping, hiss, and emotional overacting.
3. For finalists, generate multiple emotions and repeated lines, then build reusable speaker prompts from each approved synthetic reference voice using the official Qwen voice-design-then-clone workflow.
4. Add performance editing: line-level retakes, timing and pause shaping, breath control, room tone, dialogue EQ, compression, de-essing, and mix against score/ambience.
5. Compare against the locked quality rubric. Do not approve automatically; user must hear and explicitly approve each final character voice.

## Important
Qwen3-TTS is a candidate engine, not a Netflix-quality guarantee. If generated samples do not meet the cinematic dubbing bar, reject the model and do not begin episode dialogue production.
