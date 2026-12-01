# Quality Gates

## Scene-level visual QA
Check and record:
- Character identity against approved references.
- Face, age appearance, body proportions, hair, and wardrobe continuity.
- Prop design, placement, count, and continuity.
- Correct action, blocking, geography, and eyelines.
- Natural facial expression and body movement.
- Lighting, camera motion, focus, exposure, and visual consistency.
- Distortions, flicker, duplicate limbs, morphing, text artifacts, and unwanted watermarks.

## Scene-level audio QA
Check and record:
- Dialogue matches the approved script.
- No missing, duplicated, or invented spoken lines.
- Voice identity and delivery remain consistent for each character.
- Speech is intelligible and free from clipping, severe noise, or abrupt cuts.
- Timing, pauses, ambience, and sound effects fit the scene.
- Lip-sync is acceptable wherever a visible character speaks.

## Decision policy
- PASS: all mandatory checks are supported by evidence.
- FAIL: one or more mandatory checks fail.
- REVIEW_REQUIRED: evidence is insufficient or uncertain. This blocks progression just like FAIL.
- Never turn an uncertain result into PASS.

## Repair policy
- Maximum 3 total generation attempts per scene, including the first attempt.
- Repair only the failed scene or component; do not regenerate already-approved scenes without a documented reason.
- Keep every attempt's output and QA report.
- After the third failed attempt, set status to QA_FAILED and stop the episode from advancing.

## Episode master QA
An episode passes only when:
- All scenes have visual and audio PASS.
- Approved script coverage and dialogue order are intact.
- Character, voice, wardrobe, prop, location, and timeline continuity pass.
- No unresolved sync, rendering, encoding, or playback defects remain.
- Final file is 1920×1080, 16:9, with approved frame rate and valid audio.
- Runtime is between 15 and 20 minutes.

## Season gate
A season passes only when all 8 episodes pass FINAL_MASTER_QA. Teaser creation and owner review package preparation happen only after this gate passes.

## Publishing gate
YouTube publishing is disabled by default. A human owner must review the completed season and explicitly approve publishing. No workflow may infer approval from a file upload, QA pass, or elapsed time.
