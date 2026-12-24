import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import test from "node:test";

const lockfile = readFileSync(new URL("../pnpm-lock.yaml", import.meta.url), "utf8");

function localPnpmToolImporters(source) {
  const lines = source.split(/\r?\n/);
  const start = lines.indexOf("importers:");
  if (start < 0) throw new Error("pnpm lockfile has no importers section");

  const found = [];
  for (const line of lines.slice(start + 1)) {
    if (line && !/^\s/.test(line)) break;
    const match = line.match(/^  (?:['"])?(.+?)(?:['"])?\s*:\s*$/);
    if (match && match[1].includes(".local/share/pnpm/.tools/pnpm/")) found.push(match[1]);
  }
  return found;
}

test("the committed lockfile has no machine-local pnpm tool importer", () => {
  assert.deepEqual(localPnpmToolImporters(lockfile), []);
});

test("detects a pnpm self-install importer captured from a local tool directory", () => {
  const polluted = [
    "lockfileVersion: '9.0'",
    "importers:",
    "  .:",
    "    devDependencies:",
    "      typescript:",
    "        specifier: ~7.1.2",
    "        version: 7.1.2",
    "  .local/share/pnpm/.tools/pnpm/10.34.7_tmp_2377:",
    "    dependencies:",
    "      pnpm:",
    "        specifier: 10.34.7",
    "        version: 10.34.7",
    "packages:",
  ].join("\n");

  assert.deepEqual(localPnpmToolImporters(polluted), [
    ".local/share/pnpm/.tools/pnpm/10.34.7_tmp_2377",
  ]);
});

