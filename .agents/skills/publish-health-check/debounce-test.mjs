#!/usr/bin/env node
/**
 * Dependency-free contract check for overlapping publish-health triggers.
 *
 * This fixture uses the same debounce and state-replacement module as the
 * workflow. It never reads repository secrets or contacts GitHub.
 */

import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { decideAlert, replaceStreakState } from "./debounce.mjs";

const repositoryRoot = resolve(
  fileURLToPath(new URL("../../../", import.meta.url)),
);
const workflowPath = join(
  repositoryRoot,
  ".github/workflows/publish-health-check.yml",
);
const workflow = readFileSync(workflowPath, "utf8");

assert.match(workflow, /group:\s*publish-health-check/);
assert.match(workflow, /cancel-in-progress:\s*false/);
assert.match(
  workflow,
  /name:\s*publish-health-streak[\s\S]*?overwrite:\s*true/,
);
assert.match(
  workflow,
  /steps\.alert\.outcome\s*==\s*'success'[\s\S]*?path:.*publish-health-state\/streak\.json/,
);
assert.doesNotMatch(workflow, /echo\s+["'][^"']*\$(?:GH_TOKEN|PUBLISH_HEALTH_WEBHOOK_URL)/);

function applyCheck(state, input) {
  const result = decideAlert({ previousStreak: state.streak, ...input });
  let opened = false;
  let updated = false;
  if (result.alert) {
    if (state.incidentOpen) {
      updated = true;
    } else {
      state.incidentOpen = true;
      opened = true;
    }
  }
  state.streak = result.scheduledUnhealthyRuns;
  return { ...result, opened, updated };
}

// A successful workflow_run check may observe an unhealthy live site, but it
// is a catch-up check, not a scheduled attempt. Only schedules advance this
// streak. The third scheduled failure opens one incident.
const interleaved = { streak: 0, incidentOpen: false };
const firstScheduled = applyCheck(interleaved, {
  healthy: false,
  eventName: "schedule",
});
assert.deepEqual(firstScheduled, {
  scheduledUnhealthyRuns: 1,
  immediate: false,
  alert: false,
  opened: false,
  updated: false,
});

const successfulCatchUp = applyCheck(interleaved, {
  healthy: false,
  eventName: "workflow_run",
  deployConclusion: "success",
});
assert.equal(successfulCatchUp.scheduledUnhealthyRuns, 1);
assert.equal(successfulCatchUp.alert, false);

const secondScheduled = applyCheck(interleaved, {
  healthy: false,
  eventName: "schedule",
});
assert.equal(secondScheduled.scheduledUnhealthyRuns, 2);
assert.equal(secondScheduled.alert, false);

const secondSuccessfulCatchUp = applyCheck(interleaved, {
  healthy: false,
  eventName: "workflow_run",
  deployConclusion: "success",
});
assert.equal(secondSuccessfulCatchUp.scheduledUnhealthyRuns, 2);
assert.equal(secondSuccessfulCatchUp.alert, false);

const thirdScheduled = applyCheck(interleaved, {
  healthy: false,
  eventName: "schedule",
});
assert.equal(thirdScheduled.scheduledUnhealthyRuns, 3);
assert.equal(thirdScheduled.alert, true);
assert.equal(thirdScheduled.opened, true);
assert.equal(thirdScheduled.updated, false);

const fourthScheduled = applyCheck(interleaved, {
  healthy: false,
  eventName: "schedule",
});
assert.equal(fourthScheduled.scheduledUnhealthyRuns, 4);
assert.equal(fourthScheduled.alert, true);
assert.equal(fourthScheduled.opened, false);
assert.equal(fourthScheduled.updated, true);

// A failed deploy is definitive and alerts immediately, without consuming a
// scheduled attempt.
const failedDeploy = { streak: 0, incidentOpen: false };
const immediateFailure = applyCheck(failedDeploy, {
  healthy: false,
  eventName: "workflow_run",
  deployConclusion: "failure",
});
assert.equal(immediateFailure.immediate, true);
assert.equal(immediateFailure.alert, true);
assert.equal(immediateFailure.scheduledUnhealthyRuns, 0);
assert.equal(immediateFailure.opened, true);

// A healthy successful catch-up resets state but never increments it.
const healthyCatchUp = decideAlert({
  previousStreak: 2,
  healthy: true,
  eventName: "workflow_run",
  deployConclusion: "success",
});
assert.deepEqual(healthyCatchUp, {
  scheduledUnhealthyRuns: 0,
  immediate: false,
  alert: false,
});

// Replacing the local state is atomic: write a new file beside the old one,
// then rename it into place, leaving no partial or temporary state behind.
const stateDirectory = mkdtempSync(join(tmpdir(), "publish-health-debounce-"));
const stateFile = join(stateDirectory, "streak.json");
writeFileSync(stateFile, '{"scheduledUnhealthyRuns":1}\n');
replaceStreakState(stateFile, 3);
assert.deepEqual(JSON.parse(readFileSync(stateFile, "utf8")), {
  scheduledUnhealthyRuns: 3,
});
assert.deepEqual(readdirSync(stateDirectory), ["streak.json"]);

// Run the issue steps' own shell against a stub curl. GitHub answers 404 to a
// PUT on labels, and a refused issue request must never count as an opened one.
function runWorkflowStep(name, env, refuse) {
  const step = workflow.split(`- name: ${name}\n`)[1].split(/\n {6}- name: /)[0];
  const script = step.split("run: |\n")[1].replace(/^ {10}/gm, "");
  const directory = mkdtempSync(join(tmpdir(), "publish-health-step-"));
  const outputFile = join(directory, "output");
  const callsFile = join(directory, "calls");
  writeFileSync(outputFile, "");
  writeFileSync(callsFile, "");
  writeFileSync(
    join(directory, "curl"),
    `#!/usr/bin/env node
const args = process.argv.slice(2);
const flags = args.filter(arg => /^-[a-zA-Z]+$/.test(arg)).join("");
const method = args.includes("-X") ? args[args.indexOf("-X") + 1] : "GET";
const path = args.find(arg => arg.startsWith("https://")).split("/repos/owner/repo")[1];
require("node:fs").appendFileSync(process.env.CALLS_FILE, method + " " + path + "\\n");
let status = method === "GET" ? 200 : method === "POST" ? 201 : 404;
if (method === "PATCH" && process.env.OPEN_ISSUE) status = 200;
if (method === "POST" && path === "/labels") status = 422;
if (process.env.REFUSE === method + " " + path) status = 403;
if (args.includes("-w")) process.stdout.write(String(status));
else if (method === "GET" && status === 200) process.stdout.write(process.env.OPEN_ISSUE ? \`[{"number":\${process.env.OPEN_ISSUE}}]\` : "[]");
else process.stdout.write("{}");
if (status >= 400 && flags.includes("f")) process.exit(22);
`,
    { mode: 0o755 },
  );
  const result = spawnSync("bash", ["-c", script], {
    encoding: "utf8",
    env: {
      PATH: `${directory}:${process.env.PATH}`,
      GH_TOKEN: "stub",
      REPO: "owner/repo",
      RUN_URL: "https://example.invalid/run",
      GITHUB_OUTPUT: outputFile,
      CALLS_FILE: callsFile,
      REFUSE: refuse ?? "",
      ...env,
    },
  });
  return {
    status: result.status,
    stdout: result.stdout,
    output: readFileSync(outputFile, "utf8"),
    calls: readFileSync(callsFile, "utf8"),
  };
}

const reflectStep = "Reflect result in tracking issue";
const unhealthy = { HEALTHY: "false", ALERT_UNHEALTHY: "true" };
const openedIssue = runWorkflowStep(reflectStep, unhealthy);
assert.equal(openedIssue.status, 0);
assert.match(openedIssue.output, /started=true/);
const refusedIssue = runWorkflowStep(reflectStep, unhealthy, "POST /issues");
assert.notEqual(refusedIssue.status, 0);
assert.doesNotMatch(refusedIssue.output, /started=true/);
assert.doesNotMatch(refusedIssue.stdout, /Opened a new tracking issue/);

// Closing the issue is the recovery. A refused comment only warns, and a
// refused close must never report a recovery.
const healthy = { HEALTHY: "true", ALERT_UNHEALTHY: "false", OPEN_ISSUE: "7" };
const closedIssue = runWorkflowStep(reflectStep, healthy);
assert.equal(closedIssue.status, 0);
assert.match(closedIssue.output, /recovered=true/);
assert.doesNotMatch(closedIssue.stdout, /::warning::/);
const refusedComment = runWorkflowStep(reflectStep, healthy, "POST /issues/7/comments");
assert.equal(refusedComment.status, 0, "a refused comment must not fail a recorded recovery");
assert.match(refusedComment.output.trim(), /recovered=true$/);
assert.match(refusedComment.stdout, /::warning::/);
const refusedClose = runWorkflowStep(reflectStep, healthy, "PATCH /issues/7");
assert.notEqual(refusedClose.status, 0);
assert.doesNotMatch(refusedClose.output, /recovered=true/);

const webhookStep = "Record webhook delivery failure";
const delivery = { STARTED: "true", RECOVERED: "false", FAILURE_FILE: "/nonexistent" };
const recordedFailure = runWorkflowStep(webhookStep, delivery);
assert.equal(recordedFailure.status, 0, "an existing label must not stop the delivery issue");
assert.match(recordedFailure.calls, /^POST \/labels$/m);
assert.match(recordedFailure.calls, /^POST \/issues$/m);
assert.notEqual(runWorkflowStep(webhookStep, delivery, "POST /labels").status, 0);

console.log(
  "✓ debounce contract: interleaved triggers, immediate deploy failure, single incident, safe state replacement, honest issue tracking, and secret redaction passed",
);