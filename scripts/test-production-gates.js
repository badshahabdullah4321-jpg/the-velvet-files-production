"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const root = path.join(__dirname, "..");
const loadGate = (relativePath, input) => {
  const source = fs.readFileSync(path.join(root, relativePath), "utf8");
  return new Function("$json", source)(input).json;
};

const validJob = {
  project: "THE_LAST_VAULT",
  season: 1,
  episode: 1,
  scene_id: "E01-S01",
  resolution: "1920x1080",
  aspect_ratio: "16:9",
  fps: 30,
  characters: ["Adrian Vale"],
  script_reference: "approved-script-ref",
  character_bible_reference: "approved-character-bible-ref",
  attempt: 1
};

test("valid scene job is validated but never dispatched", () => {
  const result = loadGate("automation/n8n/code/validate-scene-job.js", validJob);
  assert.equal(result.validation.status, "VALIDATED_WAITING_FOR_WORKER");
  assert.equal(result.validation.dispatch_allowed, false);
  assert.equal(result.validation.worker_configured, false);
});

test("invalid scene job is rejected and remains undispatched", () => {
  const result = loadGate("automation/n8n/code/validate-scene-job.js", {...validJob, episode: 9});
  assert.equal(result.validation.status, "REJECTED");
  assert.equal(result.validation.dispatch_allowed, false);
  assert.ok(result.validation.errors.length > 0);
});

const qaBase = {
  attempt: 1,
  visual: {status: "PASS", provider: "verified-test-provider", evidence: ["visual-report-1"], checks: [{name:"identity",status:"PASS"}]},
  audio: {status: "PASS", provider: "verified-test-provider", evidence: ["audio-report-1"], checks: [{name:"dialogue",status:"PASS"}]}
};

test("QA PASS without evidence is blocked", () => {
  const result = loadGate("automation/n8n/code/evaluate-scene-qa.js", {
    attempt: 1,
    visual: {status:"PASS"},
    audio: {status:"PASS"}
  });
  assert.equal(result.qa_gate.decision, "BLOCKED");
  assert.equal(result.qa_gate.assembly_allowed, false);
});

test("QA PASS with provider, evidence and passing checks is accepted", () => {
  const result = loadGate("automation/n8n/code/evaluate-scene-qa.js", qaBase);
  assert.equal(result.qa_gate.decision, "PASS");
  assert.equal(result.qa_gate.assembly_allowed, true);
});

test("a failed check enters a targeted repair before attempt three", () => {
  const result = loadGate("automation/n8n/code/evaluate-scene-qa.js", {
    attempt: 2,
    visual: {status:"FAIL"},
    audio: {status:"PASS", provider:"verified-test-provider", evidence:["audio-report"], checks:[{name:"dialogue",status:"PASS"}]}
  });
  assert.equal(result.qa_gate.decision, "REPAIR_REQUIRED");
  assert.equal(result.qa_gate.repair_action, "REPAIR_VISUAL");
  assert.equal(result.qa_gate.next_attempt, 3);
});

test("a failure on the third attempt stops the scene", () => {
  const result = loadGate("automation/n8n/code/evaluate-scene-qa.js", {
    attempt: 3,
    visual: {status:"FAIL"},
    audio: {status:"PASS", provider:"verified-test-provider", evidence:["audio-report"], checks:[{name:"dialogue",status:"PASS"}]}
  });
  assert.equal(result.qa_gate.decision, "QA_FAILED");
  assert.equal(result.qa_gate.assembly_allowed, false);
});
