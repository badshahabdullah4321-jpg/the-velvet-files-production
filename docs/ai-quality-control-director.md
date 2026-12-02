# AI Quality Control Director — Architecture and Operating Contract
Version 1.0 | Status: GATE ENGINE ADDED; MEDIA DETECTORS NOT YET INTEGRATED/VALIDATED

## Required per-clip checks
1. Face/reference: compare each visible character against the approved, versioned reference for the shot; report identity confidence, face visibility/occlusion, and reference version.
2. Voice identity: compare dialogue audio against the approved speaker voice profile; report speaker match/confidence and segments. Never infer identity from text alone.
3. Expression: compare requested emotional beat with observed facial expression/action; return a review score and timestamped evidence. This is advisory, not objective truth.
4. Lip-sync: align mouth motion with the assigned dialogue audio and timestamps; report offsets and confidence.
5. Prop continuity: compare expected prop IDs, counts, colours, materials and positions with detected objects and approved reference frames.
6. Scene continuity: compare location, wardrobe, lighting, screen direction, time-of-day, shot order and prior/next-shot metadata.
7. Technical media: codec, frame size, frame rate, duration, audio/video presence, black/frozen frames, decode faults, clipping/loudness and subtitle sync.

## Evidence contract
Detector adapters must emit a JSON record per check:
`{"status":"PASS|FAIL|REVIEW|NOT_RUN","evidence_id":"stable-id","confidence":0.0,"timestamps":[],"reference_version":"...","detail":"..."}`
A PASS without evidence_id is rejected. Missing detector output, missing approved reference, low confidence, or REVIEW results are HOLD; they never silently pass. Each adapter must record its model/provider/version, configuration, input asset SHA-256, output evidence path and calibrated confidence threshold.

## Gate and repair lifecycle
`INGEST → DETECT → QC_GATE`
- PASS only when every required check has valid evidence and PASS status; then enqueue the shot for the configured next stage.
- FAIL routes to REPAIR with a bounded attempt count; repaired output gets a new asset ID/hash and is fully rechecked from scratch.
- REVIEW, NOT_RUN, missing references, missing evidence or exhausted repair attempts route to HUMAN_HOLD.
- No failed or held clip is forwarded.
- The episode-level owner approval remains mandatory; shot-level auto-pass never authorizes publishing.

## Implementation now in repository
- `tools/qc_director.py`: fail-closed evidence evaluator, bounded repair decision, and optional local next-stage queue append.
- `tests/test_qc_director.py`: gate, evidence, reference, retry and path-safety tests.
- CI runs these tests and syntax checks.
This is a control-plane gate. It does not itself run face recognition, speaker verification, expression recognition, lip-sync analysis or object detection.

## Detector adapters still required
Integrate and validate separate visual/audio adapters for face embeddings, speaker embeddings, expression/action cues, audiovisual lip-sync, object/prop detection and scene continuity. Select only models with acceptable commercial terms, supported hardware and measured accuracy. Build a labelled validation set for all 14 characters, their expressions, voices, props and locations. Establish per-check precision/recall and false-accept limits before allowing automatic PASS. If no suitable licensed free model/service is available, retain HUMAN_HOLD.

## Safety and privacy
Only use original/consented voice assets and approved character references. Restrict access to source media and biometric-like face/voice embeddings. Keep hashes and audit logs. Do not use face/voice matching to identify real people; these checks are limited to fictional cast assets with rights/consent. Never upload confidential scripts or reference assets to a third party without review.

## Honest deployment status
The gate engine can decide from supplied evidence and prevent forwarding when evidence is missing or failed. The actual multimodal detectors, repair worker, persistent queue/worker runner and production media integration are not yet deployed. No clip has been tested end-to-end.


## Adapter execution and end-to-end harness (v1.1)
- `tools/run_clip_qc.py` invokes detector adapters using argv arrays (never shell strings), passes the clip, approved reference IDs and expected scene/speaker/prop metadata as JSON, validates their JSON evidence, then calls the QC gate.
- Adapter commands are configured per check in the clip job JSON. A missing command, timeout, non-zero exit, invalid JSON or PASS without evidence_id becomes NOT_RUN/HOLD, never PASS.
- Optional queue output writes PASS jobs to `next-stage.jsonl`, repair candidates to `repair.jsonl`, and unresolved jobs to `human-hold.jsonl`. These are local queue files, not a deployed distributed worker or automatic media-repair service.
- `tests/test_run_clip_qc_e2e.py` uses synthetic fixture adapters to test the full orchestration and routing. This validates software plumbing only; it is not an accuracy test of face, voice, expression, lip-sync or prop models.
- A real technical-media adapter (ffprobe wrapper) and licensed multimodal model adapters must be separately configured. Until then, production jobs remain HOLD.


## Model-backed adapter candidates and licensing gate (2026-12-02)
- Face/reference: LibreYOLO LibreFaceRec docs identify code MIT and AuraFace-v1 weights Apache-2.0, with `model.verify(image_a, image_b, threshold=...)`. Repository adapter: `detectors/face_reference_libreyolo.py`. It samples up to five frames and compares against supplied approved character-reference paths. Automatic PASS is disabled until `VELVET_FACE_SIMILARITY_THRESHOLD` is set from a labelled synthetic-cast validation set. It is not run in CI because the model package/weights and approved reference images are not present there.
- Voice identity: SpeechBrain ECAPA-TDNN model card declares Apache-2.0 and documents `SpeakerRecognition.verify_files(reference, audio)`. Repository adapter: `detectors/voice_identity_speechbrain.py`. It emits REVIEW with a score until a threshold is calibrated on approved synthetic character voice auditions; it does not blindly trust the pretrained human-speaker decision for generated voices.
- Expression recognition: no model approved. The located LibreFace toolkit is USC research license, not approved for monetized production. Use HUMAN_REVIEW until a commercially compatible model and a labelled expression test set are approved.
- Lip-sync: SyncNet code is MIT but the available weights are documented for research use; not approved for commercial/monetized episodes. Keep HUMAN_HOLD pending a commercially licensed model/weights.
- Prop/scene continuity: generic object detection cannot guarantee detection of a specific six-well box, card count, colour/material, wardrobe or shot geography. No model is approved/validated for these project-specific classes. Keep HUMAN_REVIEW until custom labelled validation data and commercially licensed weights exist.
- Technical media: existing ffprobe-based `tools/inspect_episode_media.py` remains the technical validator. It is separate from semantic face/voice checks.
- These adapters are code integrations, not a deployed service. They require approved reference stills, clean voice reference recordings, extracted dialogue audio, ffmpeg, packages/model weights, and measured validation. No such end-to-end media run is claimed.

## Structured prop/scene evidence verifier (v1.2)
- Added `detectors/prop_scene_evidence.py`. It accepts upstream detector observations plus a per-shot expected class/count manifest, checks confidence thresholds and model/version/input-hash provenance, and emits PASS/FAIL/REVIEW.
- This is an evidence verifier, not a visual model: it does not inspect pixels or discover objects. It can only check the upstream detector's claims. Missing evidence, low-confidence observations, unexpected classes or incomplete provenance cannot auto-pass.
- Exact object identity, colour/material, spatial position, six-well geometry and continuity across shots are not proven by class counts. These still require dedicated validated models and human review.
- Six synthetic tests cover exact match, missing expected item, unexpected class, low confidence, missing provenance and empty detections. Synthetic tests validate decision logic only, not detector accuracy.
