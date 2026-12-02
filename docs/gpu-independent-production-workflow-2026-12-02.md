# The Velvet Files — GPU-independent production workflow
Date: 2026-12-02
Status: Planning specification; automation not yet proven end-to-end.

## Decision
Pause all local GPU work (Kaggle, Colab, Wan, LTX local inference, GPU-worker heartbeats). Do not spend user time or free compute quota on GPU setup. This does not mean video generation is solved: the series still needs a lawful, genuinely free source of cinematic footage. Hosted generation may be evaluated only where the actual UI confirms a $0 path with no card, subscription, paid credits, or billing.

## Locked project targets
- 3 seasons, 8 episodes per season (24 total).
- 15–20 minutes per episode.
- 1080p delivery target, 16:9.
- Episodes within a season are narratively connected.
- Netflix-like cinematic intent is a quality target, not a guarantee.
- No publishing without explicit owner approval.
- Season review precedes release; teaser is made only after the season is complete.
- Free-only: no paid services, card verification, rentals, paid APIs, or billing.

## Work that can proceed without a GPU
1. Story bible: premise, themes, timeline, locations, rules, mysteries, season arcs.
2. Character bible: canonical names, age ranges, appearance, wardrobe, voice, relationships, motivations, continuity constraints.
3. Episode design: logline, synopsis, act structure, scene list, dialogue, target runtime, cliffhanger/payoff.
4. Production breakdown: per-scene location, cast, props, wardrobe, time-of-day, shot list, audio needs, VFX needs.
5. Asset registry: stable IDs for characters, props, locations, scene versions, generated clips, voice files, music and subtitles.
6. Voice workflow: dialogue segmentation, pronunciation dictionary, speaker assignment, timing, retake tracking, human review.
7. Subtitle workflow: source dialogue -> timed subtitle file -> spelling/timing/line-length checks -> final mux.
8. Edit preparation: shot order, transitions, inserts, ambience, music cues, dialogue stems, credits, episode metadata.
9. Automated checks: missing assets, broken paths, duration, frame size, aspect ratio, audio presence, subtitle presence, black/frozen frames, clipping, export integrity.
10. Review and release gates: private review copy, written approval, release checklist, then publishing.

## Episode package contract
Every episode must have a self-contained folder/package with:
- `episode.json`: season/episode IDs, title, target runtime, synopsis, continuity references, status.
- `script.md`: locked screenplay with scene headings and stable scene IDs.
- `scene_breakdown.csv`: one row per scene with location, cast, props, time, emotional beat, estimated duration.
- `shotlist.csv`: stable shot IDs, framing, movement, action, dialogue/VO, continuity notes, required visual asset.
- `dialogue.csv`: line ID, scene ID, speaker ID, exact text, pronunciation notes, delivery note, approved audio filename.
- `assets/manifest.csv`: asset ID, type, filename, source, license/permission evidence, status, checksum when available.
- `subtitles/en.srt`: timed English subtitles; additional languages are separate files.
- `edit/edit_decision_list.csv`: shot order, source asset, in/out points, transition, audio cue, notes.
- `qc/report.json`: machine checks and human review results.
- `release/approval.txt`: explicit owner approval record; absent means NOT APPROVED.

No file is treated as final merely because it exists. Status values: DRAFT, REVIEW, APPROVED, REJECTED, BLOCKED.

## Canonical IDs and continuity
- Season: S01, S02, S03.
- Episode: S01E01 through S03E08.
- Scene: S01E01-SC001.
- Shot: S01E01-SC001-SH001.
- Character: stable IDs independent of display name.
- Prop/location: stable IDs with immutable visual descriptions.
- Any change to a locked character, prop, timeline fact, or plot rule must be recorded in a continuity change log before downstream assets are regenerated.

## Voice and subtitle rules
- One canonical voice profile per character; keep a pronunciation lexicon and delivery notes.
- Dialogue text is locked before final voice generation.
- Each line has a stable line ID so retakes do not break subtitle alignment.
- Keep dialogue, narration, ambience, music, and effects as separate stems until final mix.
- Never imitate a real actor or use an unlicensed voice likeness.
- Music and sound effects must have documented commercial-use rights for the intended YouTube release.
- Subtitle QC checks spelling, speaker attribution, reading speed, overlap, timing, and safe-area placement.

## Editing and export rules
- Build a deterministic edit list from approved shot assets; do not rely on manual filename ordering.
- Normalize media properties before stream-copy concatenation. FFmpeg's concat demuxer requires compatible streams/codecs/time bases; if inputs differ, use the concat filter or a controlled re-encode instead. See official FFmpeg documentation: https://ffmpeg.org/ffmpeg-formats.html#concat and https://ffmpeg.org/ffmpeg-filters.html#concat
- Avoid unnecessary re-encoding because transcoding is lossy; re-encode only when filters, normalization, or compatibility require it. See https://ffmpeg.org/ffmpeg.html
- Final target: 1920x1080, 16:9, H.264 video + AAC audio in MP4, subject to validation against actual encoder availability.
- Runtime must be 15:00–20:00; do not pad with repeated footage to pass duration checks.
- Verify audio is present and intelligible; inspect dialogue/music balance and clipping.
- Verify subtitle file and muxed subtitle behavior separately.
- Human visual review is mandatory; automated checks cannot certify cinematic quality.

## Quality gates
1. Story gate: complete episode arc, coherent motivations, no unresolved accidental plot holes.
2. Continuity gate: faces, wardrobe, props, geography, time-of-day and screen direction remain consistent.
3. Performance gate: natural dialogue pacing, believable emotional delivery, clean pronunciation.
4. Picture gate: no malformed anatomy, flicker, warping, unwanted text/logos/watermarks, abrupt style changes, or obvious AI defects.
5. Edit gate: motivated cuts, coherent screen direction, intentional pacing, no accidental gaps or duplicate shots.
6. Sound gate: dialogue clarity, consistent levels, no clipping, rights-cleared music/effects.
7. Technical gate: valid MP4, 1080p frame size, 16:9, 15–20 min, audio present, subtitles checked, file decodes end-to-end.
8. Rights gate: retain evidence for each model, voice, music, SFX, stock, and hosted provider license/terms.
9. Owner gate: no YouTube upload until explicit approval.

## Automation boundary
The repo may automate metadata validation, naming, manifests, subtitle linting, edit-list generation, FFmpeg assembly, technical QC, and report creation on CPU-capable runners. It must not claim to generate AI footage or voices unless a real provider/runtime call produced the asset and its result was verified. Heartbeats are reserved for actually running services; no synthetic online status.

## Current honest status
- GPU worker: PAUSED / NOT CONNECTED.
- Story/episode automation: design specification only; implementation and tests pending.
- Voice generation: no final provider approved.
- Hosted video generation: no provider approved for production; LoreMotion LTX-2.5 is a generic test candidate only, not a verified 24-episode solution.
- Editing/assembly: can be implemented as CPU-side tooling; not yet end-to-end tested.
- Google Drive review storage: NOT CONNECTED / NOT VERIFIED.
- YouTube publishing: DISABLED pending explicit owner approval.

## Immediate next implementation order
1. Add structured episode/scene/shot/dialogue schemas and validators.
2. Add subtitle linting and timing checks.
3. Add deterministic CPU edit-list assembly and technical QC.
4. Add a provider-neutral asset manifest and license evidence registry.
5. Only then run one short, generic hosted-video test if the actual service offers a confirmed $0 route.
