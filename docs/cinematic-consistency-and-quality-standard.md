# The Velvet Files — Cinematic Consistency & Quality Standard

Version: 1.0
Status: DRAFT STANDARD — apply only after canon owner approval
Delivery target: 1920x1080, 16:9, 15–20 minutes per episode

## 1. Core principle
Prioritize continuity, controlled cinematography, clean sound, readable subtitles, and deliberate editing over unverified claims of "Netflix quality". This standard targets a polished, consistent live-action look; it does not promise equivalence to a Netflix production or studio VFX.

## 2. Canon lock hierarchy
1. Approved screenplay and canon bible.
2. Approved character reference sheet per character.
3. Approved prop reference sheet per locked prop.
4. Approved location, wardrobe, colour, lighting and camera reference sheets.
5. Versioned shot prompt assembled from the approved references.
6. Shot output and QC evidence.

Never invent missing canon details. If an authoritative reference is missing, mark the shot BLOCKED rather than hallucinating a substitute.

## 3. Versioned reference registry
Every reference asset must have:
- stable reference_id and subject_id
- reference_type (character, prop, wardrobe, location, lighting, palette, camera)
- canon_source and approval_status
- exact version (for example CHAR-001-v1.0)
- file path and SHA-256
- permitted use / rights evidence
- change note and approver

Reference changes require a new version. Do not silently overwrite an approved reference. A shot records the exact reference versions used.

## 4. Locked visual parameters
- Frame: 16:9, final delivery 1920x1080.
- Palette: burgundy #5A0E1B is a locked canon colour where specified; do not force it into unrelated scenes.
- Lighting: use scene-specific approved lighting references; do not invent a global lighting scheme.
- Character identity: use approved reference images and stable character descriptors; preserve face, hair, age presentation, wardrobe and silhouette only where canon confirms them.
- Props: preserve shape, count, colour, material and placement from the approved prop reference. For E01-S01-PROP-01, legacy notes specify six wells, one matte black card in well 1, five empty wells, burgundy #5A0E1B, no yellow/brass/extra cards, and SH08 as first interior reveal; verify against primary canon before generation.
- Camera: shot-specific focal length, framing, movement and screen direction must be recorded. Avoid random camera motion.
- Prompt: save exact prompt text, negative prompt, model/version, seed if supported, generation settings and reference versions. Do not claim identical seed/reference behaviour across providers unless tested.

## 5. Prompt assembly
Each shot prompt must be built from:
A. immutable project style block (versioned)
B. scene-specific approved canon block
C. character/prop/location reference IDs and versions
D. shot-specific action and camera instructions
E. technical output settings
F. negative constraints for known continuity risks

Only the shot-specific block may vary freely. Never use an ambiguous global style prompt to override scene canon. Prompt hash must be stored with shot metadata.

## 6. Colour and image pipeline
- Preserve source master; never destructively grade the only copy.
- Use one documented FFmpeg filter chain per episode/season and version it.
- Normalize exposure/white balance shot-by-shot before applying a restrained common look.
- Avoid blindly applying a LUT or forcing burgundy into neutral objects; skin tones and prop colours must remain plausible.
- Check scopes (waveform/vectorscope) where available; visual review remains mandatory.
- Upscaling 720p to 1080p does not create genuine native 1080p detail. Final 1080p export is a container/frame-size target, not proof of source detail.

## 7. Audio consistency
- Keep dialogue, ambience, music and effects on separate tracks where possible.
- Dialogue intelligibility takes priority. Use consistent loudness targets and true-peak ceiling across the episode; initial delivery target: integrated loudness around -16 LUFS stereo and true peak no higher than -1.5 dBTP, subject to final listening review.
- Use gentle compression/EQ/noise reduction; avoid pumping, clipping, metallic artefacts or over-processing.
- Record exact FFmpeg filter chain and version.
- Music/ambience must have documented commercial-use rights and SHA-256 in the asset manifest.

## 8. Subtitle consistency
- One approved font, size, outline/shadow, safe-area position and line-break convention.
- Max two lines; target <=42 characters per line and <=20 characters/second unless accessibility review approves otherwise.
- Synchronize to final dialogue edit, not draft audio.
- Subtitle linter is a preflight only; human readability and timing review required.

## 9. Automated visual QC — objective checks only
Automated checks may flag:
- wrong frame size/aspect ratio, missing audio/video stream, black/frozen frames
- abrupt brightness/flicker or severe decode errors
- known colour mismatch when the reference provides a measurable tolerance
- object-count/prop mismatch only if a validated detector is available; otherwise human inspection
- character/wardrobe drift only as a review flag, never as definitive identity proof
- prompt/reference version missing from metadata
- missing rights evidence or asset hash

A detector must not be described as reliably detecting extra cards, exact prop geometry, or character identity until validated against a labelled test set. Human review remains mandatory for canon-critical details.

## 10. Human creative approval
Each shot has separate:
- TECH_QC: PASS / FAIL / REVIEW
- CANON_QC: PASS / FAIL / REVIEW
- ARTISTIC_REVIEW: PENDING / APPROVED / REJECTED
- OWNER_APPROVAL: PENDING / APPROVED / REJECTED

Artistic review covers composition, acting, pacing, emotional credibility, realism, continuity and whether the shot feels synthetic. No automatic tool can grant artistic approval.

## 11. Release gates
No episode release unless:
- script and canon are approved
- all shots have prompt/reference versions recorded
- all assets have approved rights manifest entries and SHA-256
- technical, canon and artistic reviews pass
- final media inspector passes 1080p/16:9, runtime 15–20 minutes, audio/video presence
- owner explicitly approves release

## 12. Honest status
Current production has not generated or inspected a real episode shot. This document is a standard, not evidence of production quality. Free model output quality and capacity remain unverified.
