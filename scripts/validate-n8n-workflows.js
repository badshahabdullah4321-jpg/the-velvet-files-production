#!/usr/bin/env node
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const dir = path.join(process.cwd(), "automation", "n8n", "workflows");
const expected = [
  "SCENE_GENERATION.json",
  "VISUAL_QA.json",
  "AUDIO_QA.json",
  "REPAIR_LOOP.json",
  "FINAL_MASTER_QA.json",
];

let failed = false;
for (const filename of expected) {
  const fullPath = path.join(dir, filename);
  try {
    const workflow = JSON.parse(fs.readFileSync(fullPath, "utf8"));
    const errors = [];
    if (!workflow || typeof workflow !== "object") errors.push("root must be an object");
    if (workflow.name !== filename.replace(/\.json$/i, "")) errors.push("workflow name does not match filename");
    if (workflow.active !== false) errors.push("draft must remain inactive");
    if (!Array.isArray(workflow.nodes) || workflow.nodes.length < 2) errors.push("at least two nodes are required");
    const names = new Set((workflow.nodes || []).map((node) => node.name));
    if (names.size !== (workflow.nodes || []).length) errors.push("node names must be unique");
    const webhook = (workflow.nodes || []).find((node) => node.type === "n8n-nodes-base.webhook");
    const code = (workflow.nodes || []).find((node) => node.type === "n8n-nodes-base.code");
    if (!webhook) errors.push("Webhook node is missing");
    else if (webhook.parameters?.httpMethod !== "POST") errors.push("Webhook must use POST");
    if (!code) errors.push("Code guard node is missing");
    if (!workflow.connections || typeof workflow.connections !== "object") errors.push("connections object is missing");

    if (errors.length) {
      failed = true;
      console.error("FAIL " + filename + ": " + errors.join("; "));
    } else {
      console.log("PASS " + filename + " — valid JSON, inactive draft, POST webhook, Code guard");
    }
  } catch (error) {
    failed = true;
    console.error("FAIL " + filename + ": " + error.message);
  }
}
if (failed) process.exit(1);
console.log("All five n8n workflow drafts passed structural validation. This does not deploy or activate them.");
