// n8n Code node — Mode: Run Once for Each Item
// Unknown or missing QA results are never treated as PASS.
const input = $json ?? {};
const allowed = new Set(['PASS', 'FAIL', 'REVIEW_REQUIRED']);
const visual = input.visual?.status;
const audio = input.audio?.status;
const attempt = Number.isInteger(input.attempt) ? input.attempt : 0;

const errors = [];
if (!allowed.has(visual)) errors.push('visual.status is missing or invalid');
if (!allowed.has(audio)) errors.push('audio.status is missing or invalid');
if (attempt < 1 || attempt > 3) errors.push('attempt must be an integer from 1 to 3');

let decision = 'BLOCKED';
let repair_action = 'NONE';
let next_attempt = null;

if (errors.length === 0 && visual === 'PASS' && audio === 'PASS') {
  decision = 'PASS';
} else if (errors.length === 0 && (visual === 'FAIL' || audio === 'FAIL')) {
  if (attempt < 3) {
    decision = 'REPAIR_REQUIRED';
    repair_action = visual === 'FAIL' && audio === 'FAIL'
      ? 'REPAIR_VISUAL_AND_AUDIO'
      : visual === 'FAIL'
        ? 'REPAIR_VISUAL'
        : 'REPAIR_AUDIO';
    next_attempt = attempt + 1;
  } else {
    decision = 'QA_FAILED';
  }
} else if (errors.length === 0) {
  decision = 'REVIEW_REQUIRED';
}

return {
  json: {
    ...input,
    qa_gate: {
      decision,
      repair_action,
      next_attempt,
      errors,
      assembly_allowed: decision === 'PASS',
    },
  },
};
