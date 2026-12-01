// n8n Code node — Mode: Run Once for Each Item
// Missing, ambiguous, or unsupported QA evidence is never treated as PASS.
const input = $json ?? {};
const allowed = new Set(['PASS', 'FAIL', 'REVIEW_REQUIRED']);
const visual = input.visual ?? {};
const audio = input.audio ?? {};
const attempt = Number.isInteger(input.attempt) ? input.attempt : 0;
const errors = [];

if (!allowed.has(visual.status)) errors.push('visual.status is missing or invalid');
if (!allowed.has(audio.status)) errors.push('audio.status is missing or invalid');
if (attempt < 1 || attempt > 3) errors.push('attempt must be an integer from 1 to 3');

const hasEvidence = (result, label) => {
  if (result.status !== 'PASS') return;
  if (typeof result.provider !== 'string' || !result.provider.trim()) {
    errors.push(label + ' PASS requires a named provider');
  }
  if (!Array.isArray(result.evidence) || result.evidence.length === 0) {
    errors.push(label + ' PASS requires at least one evidence reference');
  }
  if (!Array.isArray(result.checks) || result.checks.length === 0 ||
      result.checks.some(check => !check || check.status !== 'PASS')) {
    errors.push(label + ' PASS requires non-empty checks, all marked PASS');
  }
};

hasEvidence(visual, 'visual');
hasEvidence(audio, 'audio');

let decision = 'BLOCKED';
let repair_action = 'NONE';
let next_attempt = null;

if (errors.length === 0 && visual.status === 'PASS' && audio.status === 'PASS') {
  decision = 'PASS';
} else if (errors.length === 0 && (visual.status === 'FAIL' || audio.status === 'FAIL')) {
  if (attempt < 3) {
    decision = 'REPAIR_REQUIRED';
    repair_action = visual.status === 'FAIL' && audio.status === 'FAIL'
      ? 'REPAIR_VISUAL_AND_AUDIO'
      : visual.status === 'FAIL' ? 'REPAIR_VISUAL' : 'REPAIR_AUDIO';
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
