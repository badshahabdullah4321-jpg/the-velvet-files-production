# Production QC, repair, re-render and re-QC

## Implemented orchestration
Run `python tools/repair_rerender_qc.py job.json --asset-root assets --report-dir qc/run-001`.
The job must provide:
- an existing source clip and approved character/prop/scene reference IDs;
- adapter argv arrays for face identity, voice identity, expression, lip-sync, prop continuity, scene continuity, technical media and watermark scan;
- an explicit `repair_command` and `render_command` argv list. Use `{clip}` and `{attempt}` placeholders;
- no more than three repair attempts (default two).

The loop runs all QC adapters on the initial clip. On failure it runs the configured repair, then the render command, verifies the output exists, and runs the complete QC set again. Missing adapters, missing evidence, command failure, render failure or exhausted attempts result in HOLD. Episode release still requires owner review.

## Watermark scanner
`tools/watermark_scan_adapter.py` samples video frames every five seconds, runs Tesseract OCR, and template-matches reviewed PNG/JPG logo references in all four corners. Configure `expectations.watermark_scan.text_patterns` and `logo_template_dir` in the job. The directory must contain approved logo/watermark reference templates. Missing dependencies/templates return NOT_RUN, never PASS. This is a conservative screening detector, not proof that every possible watermark is absent; a full-frame manual review remains required.

## Creative detectors: required external model adapters
The orchestration now has mandatory execution slots and evidence contracts for:
- face_reference: compare detected face embeddings with the approved per-character reference portrait and report similarity/confidence;
- voice_identity: compare speaker embeddings with the approved per-character voice reference and report similarity/confidence;
- expression: classify visible expression against the shot's expected emotion/action;
- lip_sync: compare mouth motion with aligned dialogue audio and report SyncNet-style confidence/offset;
- prop_continuity and scene_continuity: compare visual evidence with approved prop/scene references.

These must be backed by licensed, pinned model weights or a user-approved provider endpoint. No pretrained model weights, approved 14-character reference portraits/audio, or live detector endpoints are currently present in this repository. Therefore these slots remain NOT_RUN until configured; they cannot be honestly marked as real PASS. No model is downloaded implicitly and no paid API is called.

## Required evidence
Each PASS must include a unique evidence_id and detector details such as model/version, reference IDs, confidence/threshold, sampled timestamps and artifact hashes. Keep raw images/audio out of Git history; store them in the approved private review storage.

## Security / release rules
- Commands are argv arrays, never shell strings.
- Unknown failures are not automatically edited.
- Maximum three repair attempts; then human HOLD.
- Watermark FAIL blocks release. Never crop, blur, mask or cover a watermark to bypass this check.
- Re-run all detectors after every re-render, not only the failed detector.
- No episode or season publishing without explicit owner approval.
