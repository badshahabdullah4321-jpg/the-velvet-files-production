# Gemini Character Visual Production Brief

Status: PREPARATION ONLY — no images have been generated or approved by this file.
Project: The Velvet Files
Target: photorealistic, premium live-action cinematic character reference art.
Hard requirements: absolutely no watermark, logo, signature, UI overlay, text artifact, or branding; no cartoon/anime/illustration look; no invented changes to locked canon. Never claim a generated image is approved until inspected.

## Character roster
1. Adrian Vale
2. Isabella Rourke
3. Marco Venn
4. Nadia Chen
5. Elias Ward
6. Felix Cross
7. Victor Sable
8. Dr. Thomas Vale
9. Mara Voss
10. Gideon Rusk
11. Dr. Elara Saye
12. Lucien Krell
13. Rhea Mercer
14. Helena Cross

## Locked design constraint
Victor Sable: late-50s/early-60s; silver slicked-back hair; midnight-blue suit. Preserve these traits exactly. He is not present in Episode 1 Scene 1.

## Deliverables per character
A. One individual reference portrait: one person only, chest-up, neutral expression, straight-on and three-quarter views represented as separate images if the model cannot maintain a clean multi-view sheet; neutral seamless background; consistent soft studio key/fill/rim lighting; realistic skin texture, pores, natural asymmetry, believable eyes and hair; no text.
B. One expression sheet: same exact face, age, hairstyle, facial proportions, skin tone and wardrobe; 3x3 grid of nine clearly distinct expressions (neutral, subtle happiness, anger, sadness, fear, surprise, disgust, suspicion, determination). Keep camera, lighting, crop and background fixed. No labels or text inside image.
C. A machine-readable manifest recording prompt, model identifier, generation date, image dimensions, file hash, character ID and approval state.

## Visual continuity rules
- Establish each character's visual identity once; subsequent images must use that approved reference as an image input when the selected tool supports it.
- Do not use a text-only prompt as proof of face consistency.
- Compare generated face crops to the approved portrait with a documented similarity method and thresholds; calibrate thresholds on a human-reviewed sample. Similarity scores are screening signals, not proof.
- Human review required for identity, age, expression plausibility, wardrobe and canon. Any uncertain/mismatched result is HOLD, never PASS.
- Expression sheet must show one identity across all nine panels; reject duplicate expressions, distorted anatomy, asymmetrical eye drift, hair/wardrobe drift or inconsistent age.
- Keep character-specific wardrobe and distinguishing traits consistent across shots.
- Do not invent character backstories, sensitive traits, ethnicities or exact appearances not established in canon. Propose designs where canon is silent and mark them PROPOSED_PENDING_APPROVAL.

## Required automated QC report
For each character: portrait file present; expression sheet present; image dimensions; watermark/logo OCR and visual scan result; number of faces per panel; face detection confidence; face-embedding similarity matrix across expression panels; face-to-reference similarity; image hash; QC result PASS/FAIL/HOLD; reviewer decision.
Missing model support, missing reference, missing report, or inconclusive result => HOLD.

## Execution and cost gate
Use only a Gemini image model/API entitlement explicitly confirmed as $0 with no card, no billing, and adequate quota. Do not call an image-generation API unless its current official pricing shows a free tier for that exact model. Do not enable billing, upgrade, or incur charges. If no qualifying free image-generation entitlement exists, stop image generation and report the blocker; do not silently substitute a paid model.

## Output folder proposal
production/visuals/portraits/<character_id>/
production/visuals/expression-sheets/<character_id>/
production/visuals/qc/<character_id>.json
production/visuals/manifest.json

## Completion criteria
14 individual approved portraits + 14 approved expression sheets + 14 QC reports + manifest. Until all are present and reviewed, overall status remains INCOMPLETE.