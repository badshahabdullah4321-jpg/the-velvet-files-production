# Free GPU Provider Ladder — Live Execution Status
Date: 2026-12-02
Project: The Velvet Files

## Decision and execution boundary
The required provider order is fixed:
1. Kaggle — first Wan 2.2-compatible GPU hardware test.
2. Lightning AI — second candidate; verify the free L4 24 GB entitlement before any workload.
3. Google Colab — backup GPU check only.
4. Hugging Face ZeroGPU — short compatibility/model tests only.

No provider is marked CONNECTED or PASS without a real authenticated session, GPU report, bounded test result, and cost/quota evidence. No card, billing activation, paid credits, GPU rental, quota circumvention, or production workload is permitted.

## Current evidence

| Provider | Existing project preparation | Actual account/runtime execution | Decision |
|---|---|---|---|
| Kaggle | T4×2 diagnostic notebooks and kernel metadata already exist. Hardware-only preflight is designed to avoid model downloads. | NOT VERIFIED in this run. Kaggle account credentials are not available to the repository connector; no kernel launch or fresh GPU report was obtained. | FIRST TEST; HOLD pending actual run |
| Lightning AI | Candidate documented; free signup starts with 5 credits, while adding a card is not allowed for this project. L4 24 GB is the target to verify. | No connected Lightning account or Studio/GPU session is available to this automation. | SECOND; HOLD pending user account entitlement |
| Google Colab | GPU runtime diagnostic notebook exists in the repository/Library. | No authenticated Colab runtime or selected GPU is accessible to this automation. | BACKUP; HOLD pending actual runtime |
| Hugging Face ZeroGPU | Public shared-GPU route is suitable only for very short experiments; free user quota documented as 5 GPU minutes/day. | No project-specific Space/model test or authenticated run has been verified here. | SHORT TESTS ONLY |

## Existing test assets
- Kaggle T4×2 diagnostic: https://github.com/badshahabdullah4321-jpg/the-velvet-files-production/blob/main/kaggle/t4x2-gpu-diagnostic.ipynb
- Kaggle T4×2 smoke test: https://github.com/badshahabdullah4321-jpg/the-velvet-files-production/blob/main/kaggle/t4x2-gpu-smoke-test.ipynb
- Kaggle no-download preflight: https://github.com/badshahabdullah4321-jpg/the-velvet-files-production/blob/main/gpu-worker/Velvet_Files_Kaggle_GPU_Preflight_No_Download.ipynb
- Colab GPU diagnostic: https://github.com/badshahabdullah4321-jpg/the-velvet-files-production/blob/main/gpu-worker/Velvet_Files_Free_GPU_Runtime_Check.ipynb

## Wan 2.2 compatibility gate
A Kaggle T4×2 report is not enough to assume 32 GB unified VRAM. The GPUs are separate devices; standard single-device model loading does not automatically pool them. The Wan 2.2 path must be tested against the exact model variant, quantization/offload strategy, host RAM, disk, and actual per-GPU memory. Do not download large weights until the no-download preflight passes and a bounded test plan is approved.

## Required pass evidence
For each provider record:
1. Provider account/runtime identity and accelerator name.
2. GPU count, per-device VRAM, CUDA/runtime version.
3. Actual framework CUDA check and small bounded compute smoke test.
4. Exact model/variant and memory fit, only after preflight.
5. Session/quota remaining before and after the test.
6. Confirmation that cost remained $0 and no card/billing was enabled.
7. For any generated media: real MP4 artifact, ffprobe validation, visual inspection, watermark check, and license evidence.

## What can be automated now
Repository-side test notebooks and runbooks are prepared. Account sign-in, selecting/starting an external hosted runtime, and accepting that provider's account-specific terms cannot be performed through the currently connected GitHub/GitLab/Dropbox tools. Credentials must remain in the provider's own secret store; never paste API keys into chat or commit them.

## Current overall result
- Kaggle: PREPARED; NOT RUN / NOT CONNECTED.
- Lightning AI: CANDIDATE; ACCOUNT NOT CONNECTED.
- Colab: PREPARED BACKUP; NOT RUN / NOT CONNECTED.
- Hugging Face ZeroGPU: TEST-ONLY; NO PROJECT TEST RUN.
- Wan 2.2 production GPU worker: NOT CONNECTED.
- Production render: BLOCKED.
