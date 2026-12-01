# n8n Workflow Implementation

Five inactive workflow export drafts are stored in `workflows/`:
- `SCENE_GENERATION.json`
- `VISUAL_QA.json`
- `AUDIO_QA.json`
- `REPAIR_LOOP.json`
- `FINAL_MASTER_QA.json`

These files are valid JSON workflow drafts and were parsed/checked after commit. They are **not deployed** to the user's n8n Cloud instance.

## Import
In n8n, use the workflow menu's Import from File option and select each JSON file after downloading it from this private repository. Keep every imported workflow inactive until its inputs, credentials, worker endpoint, and test result have been reviewed. Do not overwrite the user's existing SCENE_GENERATION draft; import the repository copy as a separate draft first.

## Workflow responsibilities
1. SCENE_GENERATION — validate scene job payload and explicitly block dispatch until a real worker exists.
2. VISUAL_QA — record a trusted provider's visual result; it does not inspect pixels by itself.
3. AUDIO_QA — record a trusted provider's audio result; it does not analyze audio by itself.
4. REPAIR_LOOP — enforce the maximum of 3 total attempts and block automatic dispatch until a worker exists.
5. FINAL_MASTER_QA — enforce scene QA, 1080p, 16:9, 15–20 minute runtime, and owner-review gate.

## Current state
- n8n Cloud ↔ GitHub credential: user confirmed repository data is visible in n8n.
- User's existing SCENE_GENERATION canvas is a partial draft; its HTTP Request node is intentionally unconfigured.
- No remote GPU/video worker or verified visual/audio QA endpoint exists.
- Google Drive delivery is not yet verified.
- YouTube publishing is disabled.

## Safety
- Never store API keys, passwords, access tokens, or webhook URLs in this repository.
- No paid service or billable GPU is permitted without explicit owner approval.
- Do not activate workflows requiring missing endpoints.
- QA results that are missing, ambiguous, or unverified must block progression.
- Publishing requires explicit owner approval after season review.
