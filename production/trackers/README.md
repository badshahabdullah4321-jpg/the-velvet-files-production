# The Velvet Files — 24-Episode Production Tracker

**Tracker:** [24-episode-production-tracker.csv](24-episode-production-tracker.csv)

## Scope
- 3 seasons × 8 episodes = 24 episodes.
- Target runtime: 15–20 minutes per episode.
- Delivery target: 1920×1080, 16:9.
- GPU/video generation is currently paused; no production render has been verified.
- Every row starts as not started. `TBD` means the canonical episode title has not been entered here; it does not authorize inventing or changing story canon.

## Status values
- Work stages: `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, `READY_FOR_REVIEW`, `PASS`, `FAIL`.
- Owner approval: `NOT_APPROVED`, `APPROVED`, `REJECTED`.
- YouTube release: `NOT_PUBLISHED`, `SCHEDULED`, `PUBLISHED`, `WITHHELD`.

## Column guide
- `package_scaffold`: episode folder and required package files exist.
- `script_status`: canonical script is complete and locked.
- `scene_shotlist_status`: scene breakdown and shot list are complete and continuity-checked.
- `dialogue_voice_status`: dialogue is validated; voice profile and audio are assigned and reviewed.
- `visual_assets_status`: visual assets exist, match character/prop continuity, and have documented rights.
- `video_generation_status`: actual source clips have been generated and inspected.
- `edit_assembly_status`: episode timeline is assembled and exported.
- `subtitles_status`: subtitle file passes linting and timing review.
- `technical_qc_status`: final media passes the technical inspector (runtime, resolution, streams, format).
- `creative_review_status`: human review confirms story, performance, continuity, picture and sound quality.
- `owner_approval_status`: explicit owner decision on the finished episode.
- `youtube_release_status`: publishing state; never mark approved or published without evidence.

## Release gates
1. Do not mark video generation as PASS until an actual generated clip or episode file exists and has been inspected.
2. Do not mark technical QC as PASS based only on code tests. Run the inspector on the actual final MP4.
3. Do not mark creative review as PASS automatically; it requires human review.
4. Do not set owner approval to APPROVED without the user's explicit approval.
5. Do not publish or schedule any episode before explicit owner approval.
6. Do not mark a season complete or produce its teaser until all eight episodes in that season have passed their required gates.
7. A green GitHub CI run validates tooling only; it is not evidence that an episode has been produced.

## Updating the tracker
Update the relevant cell only when there is evidence (package path, generated file, QC report, review decision, or approval). Keep blockers and next action current. Never turn a blocked or unverified stage into PASS to make the dashboard look complete.

## Current baseline
All 24 episodes are registered. Actual episode production has **not** started. The tracker intentionally records all production stages as `NOT_STARTED`, owner approval as `NOT_APPROVED`, and YouTube release as `NOT_PUBLISHED`.
