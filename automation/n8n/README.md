# n8n Workflow Implementation

This directory contains code-node logic and contracts for the five planned n8n workflows. It is not a deployed n8n export.

## Planned workflows
1. SCENE_GENERATION
2. VISUAL_QA
3. AUDIO_QA
4. REPAIR_LOOP
5. FINAL_MASTER_QA

## Current state
- n8n Cloud ↔ GitHub credential: user confirmed repository data is visible in n8n.
- SCENE_GENERATION exists in the user's n8n workspace as a partial draft; its HTTP Request node is intentionally unconfigured.
- No remote GPU worker or verified visual/audio QA endpoint exists.
- Do not activate generation or QA workflows that require missing endpoints.
- Do not store n8n credentials, webhook URLs, or tokens in this repository.

## Code-node files
- `code/validate-scene-job.js`: validates incoming scene job data and marks it ready for dispatch only when required fields are present.
- `code/evaluate-scene-qa.js`: applies strict QA and repair gating. Unknown results block progression.

## Safe integration sequence
1. Validate payloads with the code-node logic.
2. Connect only to a real, tested worker endpoint after checking free quota, commercial-use rights, watermark policy, and billing requirements.
3. Keep visual and audio QA independent.
4. Retry only the failed scene/component; maximum 3 total attempts.
5. Keep publishing disabled until owner review and explicit approval.

## Important
The JavaScript files are snippets for n8n Code nodes. They do not call external services and cannot generate media by themselves.
