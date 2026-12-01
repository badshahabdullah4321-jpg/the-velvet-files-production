# Production Architecture

## Design principle
n8n Cloud coordinates jobs. It is not itself a GPU renderer and cannot access an assumed local filesystem. Heavy rendering must run on a separately configured worker exposed through a real, tested API endpoint.

## Workflows
| Workflow | Responsibility | Release condition |
|---|---|---|
| SCENE_GENERATION | Validate scene request, load approved story/character references, create assets, save metadata | Assets saved with attempt and provenance metadata |
| VISUAL_QA | Check character identity, appearance, action, continuity, and visual defects | Explicit PASS with evidence |
| AUDIO_QA | Check dialogue, voice consistency, intelligibility, timing, and sync | Explicit PASS with evidence |
| REPAIR_LOOP | Retry only failed assets | Maximum 3 total attempts per scene |
| FINAL_MASTER_QA | Validate assembled episode and block release on unresolved failures | All mandatory checks PASS |

## Integration boundaries
- n8n Cloud is the orchestrator.
- GitHub stores versioned project instructions, schemas, and code.
- A remote GPU worker is a separate dependency. Its URL must not be invented or filled with a placeholder that can accidentally run.
- FFmpeg, speech models, image/video models, and vision QA models must be installed on a real worker before the workflow can call them.
- Storage must be verified before sending large assets. GitHub is not the episode-video storage destination.
- Google Drive is the intended review destination, but delivery remains disabled until its connection and permissions are tested.

## Data flow
1. An approved scene request enters n8n.
2. Input is validated against the project schema.
3. The worker generates assets and returns artifact references plus logs.
4. Visual and audio QA run independently.
5. Any failure enters the repair loop for the affected scene only.
6. A scene is eligible for assembly only after both QA tracks pass.
7. The completed episode enters FINAL_MASTER_QA.
8. A season is eligible for review only after all 8 episodes pass.
9. Owner reviews the season package. Publishing remains blocked until explicit approval.

## Operational constraints
- Free-tier quotas are variable and must be checked before activation.
- No payment method, paid upgrade, or billable compute is permitted without explicit owner approval.
- GitHub Actions must not be used for GPU rendering. Any CI workflow must be lightweight and quota-aware.
- Do not run duplicate generation jobs for the same scene/attempt.
