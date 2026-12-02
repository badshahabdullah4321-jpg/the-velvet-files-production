# Kaggle T4×2 GPU bridge

## Purpose
This is a manual, quota-conscious GPU diagnostic bridge for the Velvet Files production repository. Kaggle is used only for work that requires GPU compute. CPU work remains in GitHub/GitLab.

## Current notebook
`t4x2-gpu-diagnostic.ipynb` checks `nvidia-smi`, PyTorch CUDA visibility, GPU count/VRAM, and runs a small matrix-multiplication smoke test on each visible GPU. It does not download models, generate media, or upload data.

## First run (one-time)
1. Open Kaggle Code and import this notebook from the GitHub repository, or upload the `.ipynb` file.
2. In Notebook Settings, select GPU (T4×2 if still available). Keep Internet disabled for this diagnostic.
3. Run all cells once and inspect the GPU count, VRAM and smoke-test results.
4. Stop the notebook after the diagnostic so the GPU session does not consume quota.

## Automation bridge (not yet activated)
GitHub Actions can dispatch Kaggle kernels using Kaggle's official API/CLI, but it requires Kaggle API credentials stored privately as GitHub Actions secrets (`KAGGLE_USERNAME` and `KAGGLE_KEY`). Never commit these values or paste them into chat. The workflow must remain manual-only and quota-aware. Credentials have not been added, and no Kaggle job has been launched by GitHub yet.

## Production gates
A passing diagnostic does not establish that a video model fits in T4×2 VRAM, that free quota is sufficient, or that any model/provider is watermark-free and commercially usable. Production generation stays blocked until those are verified. Final target remains 720p generation → QC → 2560×1440 upscale, with zero watermark and explicit owner approval before YouTube publishing.
