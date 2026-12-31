#!/usr/bin/env node
/**
 * Runs the issue steps of the publish health check workflow against a stub
 * curl. It never reads repository secrets or contacts GitHub. It lives outside
 * the skill package because it starts programs, which the security scan reports.
 */

import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const workflow = readFileSync(new URL("../.github/workflows/publish-health-check.yml", import.meta.url), "utf8");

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

console.log("✓ publish health steps: refused issues, comments, closes and labels are reported honestly");
