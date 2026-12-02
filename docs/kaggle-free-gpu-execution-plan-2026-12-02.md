# Kaggle Free GPU Execution Plan — 2026-12-02

## Current decision

Kaggle is the next free compute candidate for a controlled hardware check. It is not yet an approved production render worker. No GPU runtime has been connected or tested for this project in this step.

## Verified platform facts

- Kaggle's own GPU tips describe a weekly GPU quota of 30 hours, sometimes higher depending on demand/resources, with weekly reset and possible queueing during busy periods: https://www.kaggle.com/page/GPU-tips-and-tricks
- Kaggle's notebook documentation says CPU/GPU sessions can run up to 12 hours and provides 20 GB of auto-saved working disk: https://www.kaggle.com/docs/notebooks
- NVIDIA's Kaggle deployment guide documents choosing GPU T4 x2 in Notebook Settings > Accelerator and warns that starting a GPU session consumes Kaggle quota: https://docs.nvidia.com/datascience/deployment/latest/platforms/kaggle/
- The account's actual remaining quota and actual accelerator availability must be read from the user's Kaggle UI. Do not assume a fresh 30 hours or that a T4 runtime is currently available.
- T4 x2 is two separate GPUs. Do not add their VRAM together or assume a normal single-device pipeline will automatically shard across both.

## Project safeguards

1. Use the separate notebook `gpu-worker/Velvet_Files_Kaggle_GPU_Preflight_No_Download.ipynb`.
2. Run only the hardware report first. It installs nothing, downloads no model weights, renders no video, and sends no heartbeat.
3. If any safety gate fails, stop. Do not download weights.
4. If all gates pass, do not immediately load LTX-2.5. Its published minimum hardware requirements exceed this free T4-class target.
5. The older LTX-Video 2B distilled FP8 remains a research candidate only. Before loading, verify exact component sizes, revision, dependency compatibility, one-T4 memory fit, host RAM headroom, disk headroom, license, and a rollback-safe short test plan.
6. Do not attempt to combine separate Kaggle notebooks or multiple T4s as if they were one large GPU.
7. Stop the GPU session immediately after the preflight to conserve quota.
8. No production heartbeat until a real MP4 is generated, ffprobe-validated, visually inspected, and the authenticated heartbeat is accepted.
9. No paid services, card verification, billing, subscriptions, quota circumvention, or multiple accounts.
10. No YouTube publishing without the user's explicit approval.

## Notebook link

Colab-style Kaggle notebook source in GitHub:
`gpu-worker/Velvet_Files_Kaggle_GPU_Preflight_No_Download.ipynb`

GitHub:
https://github.com/badshahabdullah4321-jpg/the-velvet-files-production/blob/main/gpu-worker/Velvet_Files_Kaggle_GPU_Preflight_No_Download.ipynb

Kaggle:
https://www.kaggle.com/code

## Status

- Kaggle hardware preflight notebook: CREATED and JSON-validated.
- Kaggle runtime hardware: NOT YET TESTED.
- Video model: NOT LOADED.
- Video generation: NOT TESTED.
- GPU worker heartbeat: NOT CONNECTED.
- Production readiness: NOT APPROVED.
