# Season 1 Production Asset Readiness

Last checked: 2026-12-02

## Release and source-of-truth rules
- Delivery target: 1920x1080, 16:9, 15–20 minutes per episode.
- No watermark, logo, branding overlay, or attribution mark may appear in any delivered frame/audio asset.
- Missing source material is a hard HOLD. Do not invent, silently replace, or infer a canonical screenplay.
- No episode or season may be marked complete without the actual media, technical QC, creative QC, rights evidence, and owner approval.

## Canonical character roster
| # | Character | Portrait | Expression sheet | Voice audition |
|---|---|---|---|---|
| 1 | Adrian Vale | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 2 | Isabella Rourke | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 3 | Marco Venn | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 4 | Nadia Chen | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 5 | Elias Ward | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 6 | Felix Cross | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 7 | Victor Sable | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 8 | Dr. Thomas Vale | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 9 | Mara Voss | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 10 | Gideon Rusk | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 11 | Dr. Elara Saye | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 12 | Lucien Krell | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 13 | Rhea Mercer | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |
| 14 | Helena Cross | NOT_VERIFIED | NOT_VERIFIED | GENERATED_UNREVIEWED |

## Character visual preparation
- Written appearance designs for all 14 characters are locked in the principal and recurring-supporting character bibles.
- Character-specific portrait and expression-sheet prompts are prepared in [character-prompts-v1.md](../visuals/character-prompts-v1.md).
- Prompt preparation is not image generation or approval. All 14 portraits and 14 expression sheets remain NOT_VERIFIED.
- Image generation remains gated on a verified $0/no-card entitlement, commercial-use rights in the user's territory, documented quota, and zero-watermark output.

## Voice generation evidence
- GitLab pipeline: https://gitlab.com/the-dominion/velvet-files-renderer/-/pipelines/3142015187
- Successful 14-character Kokoro audition job: https://gitlab.com/the-dominion/velvet-files-renderer/-/jobs/18560679374
- Job log reports VOICE_WAV_PASS for C01–C14 and ALL_14_AUDITIONS_GENERATED.
- Character-to-preset mapping and generated WAV durations are indexed in [VOICE-AUDITION-INDEX.md](VOICE-AUDITION-INDEX.md); every audition remains NOT_LISTENED.
- Artifacts: 31 matching files, ZIP archive 2,769,422 bytes; artifact expiry 2026-12-09.
- This is technical generation evidence only. Human listening, character-to-voice suitability approval, dialogue acting review, and final audio QC remain NOT_DONE.
- These files remain GitLab job artifacts; they have not been copied to Dropbox.

## Screenplay and story source
- E01 canonical title: The Velvet Box.
- Known canonical metadata from prior project record: 2,524 words / 244 spoken lines; Scene 1 has 11 shots.
- Canonical screenplay file itself: NOT_FOUND_IN_CURRENT_GITHUB_REPO, GITLAB_RENDERER_REPO, OR CONNECTED DROPBOX STORY/SCRIPT FOLDERS.
- E01 shot list, dialogue, scene breakdown and remaining Season 1 scripts: NOT_VERIFIED.
- Do not reconstruct missing lines from metadata. Production remains HOLD until the canonical screenplay and shot assets are restored.

## Storage inspection
- Connected Dropbox root: `/AI Series Studio`.
- `01_Story_Bibles`: empty at last check.
- `02_Scripts`: empty at last check.
- `03_Assets/Characters`: empty at last check.
- `03_Assets/Voices`: empty at last check.
- `04_Episodes/Season 1`: empty at last check.
- `07_Final_Masters`: empty at last check.
- GitHub review templates exist under `review/templates/`; no episode MP4 or verified review-copy link exists.

## Current blockers
1. Canonical screenplay and episode assets must be restored.
2. Free no-card GPU compute capable of the selected video model is not verified. GitLab shared runner is CPU-only; the previously reported Kaggle T4×2 runtime has not completed a reliable production smoke test or authenticated automation bridge.
3. No hosted video provider has been verified against all required gates: $0/no-card, commercial rights, zero visible watermark, documented quota, and usable output quality.
4. Character portraits/expression sheets and face-consistency evidence are not verified.
5. Fourteen voice auditions are generated but not listened to or approved; audio QC is not complete.
6. Final episode masters and independent Dropbox review-copy upload/read-back do not exist.

## Compute/model assessment
- Wan 2.2 TI2V-5B remains a candidate, not an activated production provider. Published deployment guidance commonly requires about 24 GB GPU memory for 720p; two T4 GPUs do not automatically combine their VRAM into one 24 GB device. The GitLab shared runner has no NVIDIA GPU.
- Do not activate paid compute, billing, or card verification. Do not mark GPU readiness based only on accelerator selection.

## Season 1 gate
Status: `BLOCKED_NOT_STARTED`.
Do not begin final episode rendering until the canonical screenplay is restored and a compatible, evidence-backed free compute/provider path is available. Do not publish without explicit owner approval after complete-season review.
