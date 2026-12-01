// n8n Code node — Mode: Run Once for Each Item
// Validates a scene request but NEVER dispatches it. A real, tested worker
// and an explicit owner-approved enablement step are still required.
const input = $json ?? {};
const errors = [];

const requiredString = (key) => {
  if (typeof input[key] !== 'string' || input[key].trim() === '') {
    errors.push(`Missing or invalid string: ${key}`);
  }
};

requiredString('project');
requiredString('scene_id');
requiredString('script_reference');
requiredString('character_bible_reference');

if (input.project !== 'THE_LAST_VAULT') errors.push('project must be THE_LAST_VAULT');
if (!Number.isInteger(input.season) || input.season < 1 || input.season > 3) errors.push('season must be an integer from 1 to 3');
if (!Number.isInteger(input.episode) || input.episode < 1 || input.episode > 8) errors.push('episode must be an integer from 1 to 8');
if (input.resolution !== '1920x1080') errors.push('resolution must be 1920x1080');
if (input.aspect_ratio !== '16:9') errors.push('aspect_ratio must be 16:9');
if (!Number.isInteger(input.fps) || input.fps < 1) errors.push('fps must be a positive integer');
if (!Array.isArray(input.characters)) errors.push('characters must be an array');
if (!Number.isInteger(input.attempt) || input.attempt < 1 || input.attempt > 3) errors.push('attempt must be an integer from 1 to 3');

const valid = errors.length === 0;
return {
  json: {
    ...input,
    validation: {
      status: valid ? 'VALIDATED_WAITING_FOR_WORKER' : 'REJECTED',
      errors,
      dispatch_allowed: false,
      worker_configured: false,
      note: 'Validation only. No generation request was sent; dispatch remains disabled until a real worker is configured and tested.',
    },
  },
};
