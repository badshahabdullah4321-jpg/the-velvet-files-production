# GPU Engine Alternative Audit — 2026-12-02

## Decision

Do not retry Wan 2.1 in the current Colab workflow. The user reports repeated system-RAM exhaustion, and the current notebook has not passed a real render.

Lightricks now recommends **LTX-2.5** for new projects and marks LTX-Video v0.9.x as legacy/no longer actively developed. However, official LTX-2.5 minimum requirements are 32GB+ GPU VRAM, 32GB system RAM, and 100GB free storage. That is not a realistic fit for a typical free Colab T4 session, so LTX-2.5 is NOT a free-Colab candidate.

The older **LTX-Video 2B distilled FP8 (0.9.8)** remains only a research candidate. Its transformer file is 4.46GB, but it also requires text encoder/VAE components and generation memory. The official README calls it light-VRAM relative to larger models, not Colab-safe. No render has been proven.

## Evidence

- Official model card: https://huggingface.co/Lightricks/LTX-Video
- Official source repository: https://github.com/Lightricks/LTX-Video
- Official license file: https://huggingface.co/Lightricks/LTX-Video/blob/main/LTX-Video-Open-Weights-License-0.X.txt
- The model card lists 2B distilled and 2B distilled FP8 as smaller/light-VRAM variants. It does not publish a guaranteed Colab system-RAM requirement or guarantee T4 compatibility.
- The model card's general guidance says resolutions should be divisible by 32 and frame counts of the form 8n+1; it says best results are under 720×1280 and below 257 frames.
- The repository README now describes LTX-Video v0.9.x as legacy and points to LTX-2.5 for new projects. Do not silently substitute LTX-2.5: its runtime, model size, license, and free availability require a separate audit.

## License review

The official LTXV Open Weights License 0.X applies to versions released since v0.9.6. It grants a royalty-free limited license subject to its use restrictions. It also says entities with annual revenue of at least USD 10,000,000 must obtain a separate paid commercial-use license. The output section says Lightricks claims no rights in generated output, subject to the agreement.

This is not legal advice. Before monetized publishing, retain the exact model-version license in the project and verify the user's publishing/entity circumstances and all use restrictions. The license includes a machine-generated-content disclosure requirement in specified contexts; do not hide AI provenance.

## Safety / cost gates

- No paid GPU, card verification, billing, paid API, or subscription.
- No multi-account or quota-limit circumvention.
- No heartbeat until a real render is created, validated, and the authenticated heartbeat is accepted.
- No production/1080p claim based on a short low-resolution smoke test.
- No season production until model load, short render, ffprobe validation, visual inspection, resource usage, license, and monetization checks pass.
- A 2B parameter count or smaller checkpoint does not prove that the complete pipeline will fit available system RAM or VRAM.

## Next technical sequence

1. Build a separate LTX 2B candidate notebook; leave the Wan notebook intact for audit history.
2. First cell reports runtime RAM, free RAM, GPU name, VRAM, CUDA, and disk; it must stop before downloading weights if hardware is unsuitable.
3. Pin exact model revision, package versions, and model files; avoid unbounded latest-version installs.
4. Load only the 2B checkpoint and required components; do not load optional upscalers for the first smoke test.
5. Generate a very short low-resolution test from a supplied still image (image-to-video), validate MP4 metadata, then inspect output.
6. Only after a successful test, report an authenticated GPU heartbeat.

## Current status

LTX 2B is **RESEARCH_CANDIDATE — NOT TESTED**. GPU worker remains **NOT_CONNECTED**. No production render has been claimed.


## New findings — 2026-12-02

- Official LTX-Video repository states LTX-2.5 supersedes v0.9.x and that v0.9.x is no longer actively developed.
- Official LTX-2.5 system requirements: minimum 32GB+ NVIDIA VRAM, 32GB system RAM, 100GB free storage, CUDA 12.7+; recommended A100 80GB/H100. This excludes ordinary free Colab T4 environments.
- LTX-Video 2B distilled FP8 transformer file is 4.46GB, but this is not the complete pipeline footprint. The official FP8 config references a PixArt text encoder and a spatial upscaler; optional prompt-enhancer components also exist in the config. Do not assume the transformer file size is total RAM/VRAM usage.
- A separate no-download diagnostic notebook has been added: `gpu-worker/Velvet_Files_GPU_Resource_Preflight_No_Download.ipynb`. It only reports RAM, VRAM, and free disk; it does not install packages, download weights, generate a clip, or send a heartbeat.
- Project safety gates in that notebook (not vendor requirements): >=12 GiB VRAM, >=16 GiB available system RAM, and >=20 GiB free disk. Failure means STOP before model download. Passing is not a guarantee of successful inference.
- Current decision: do not build/run a model-loading notebook until the hardware report passes. If it fails, stop and investigate a genuinely different free compute option; do not loop through the same Colab crash.
