#!/usr/bin/env node
// Replace each skill copy in this registry that fell behind the sibling
// repository that owns it. Ownership comes from docs/skill-surfaces.json and
// each package's declared origin, as in check-skill-surfaces.mjs.
//
// Reads committed files only and never runs code from a sibling repository.
// Without --write it reports what it would change. Node built-ins only.
//
//   node scripts/sync-owned-skills.mjs --checkout owner/repository=<path> ...
//        [--write] [--summary <file>] [--paths <file>] [--date YYYY-MM-DD]

import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { chmodSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { inspectSurfaces, normalizeRepository } from "./check-skill-surfaces.mjs";
import { readCommittedSurfaces } from "./committed-skill-files.mjs";

const FILE_MODES = new Map([["100644", 0o644], ["100755", 0o755]]);

export function readVersion(files) {
  const text = files.find(({ path }) => path === "SKILL.md")?.bytes.toString("utf8") ?? "";
  const raw = text.replace(/\r\n/g, "\n").match(/^---\n([\s\S]*?)\n---/)?.[1] ?? "";
  return raw.match(/^[ \t]*version:[ \t]*["']?([^"'\s]+)/m)?.[1] ?? "";
}

/** True when both versions are plain x.y.z and the first is lower. */
export function isOlder(version, than) {
  const parse = (value) => value.match(/^(\d+)\.(\d+)\.(\d+)$/)?.slice(1).map(Number);
  const [left, right] = [parse(version), parse(than)];
  if (!left || !right) return false;
  const index = left.findIndex((part, position) => part !== right[position]);
  return index !== -1 && left[index] < right[index];
}

/** List the outdated copies, and the ones a person has to look at first. */
export function planSync(ledger, checkouts) {
  const registry = normalizeRepository(ledger.registry);
  const result = inspectSurfaces(ledger, checkouts, { committed: true });
  const packages = new Map();
  for (const [name, repository] of Object.entries(ledger.repositories)) {
    const key = normalizeRepository(name);
    if (!checkouts.has(key)) continue;
    const tree = readCommittedSurfaces(checkouts.get(key), repository.surfaces);
    for (const pkg of tree.packages) packages.set(`${key}:${pkg.path}`, pkg);
  }
  const updates = [];
  const held = result.ownerMissing.map(({ skill, declared_origin: origin }) => ({
    skill, reason: `${origin} no longer has this skill on its owner surface`,
  }));
  for (const pair of result.pairs) {
    const owner = normalizeRepository(pair.owner.repository);
    if (normalizeRepository(pair.copy.repository) !== registry || owner === registry) continue;
    if (!pair.owner_verified || pair.difference === "identical") continue;
    const source = packages.get(`${owner}:${pair.owner.path}`);
    const target = packages.get(`${registry}:${pair.copy.path}`);
    const from = readVersion(target.files);
    const to = readVersion(source.files);
    const special = source.files.find(({ mode }) => !FILE_MODES.has(mode));
    if (special) held.push({ skill: pair.skill, reason: `${special.path} is not a regular file` });
    else if (isOlder(to, from)) held.push({ skill: pair.skill, reason: `the copy here is ${from}, newer than ${to} in its home` });
    else updates.push({
      skill: pair.skill, path: pair.copy.path, from, to,
      repository: pair.owner.repository, commit: result.inspectedCommits[owner], files: source.files,
    });
  }
  return { updates, held };
}

/** Files that only exist here, or differ from the last commit. Replacing a package would destroy them. */
function localChanges(updates, root) {
  const args = ["status", "--porcelain", "--untracked-files=all", "--ignored", "--", ...updates.map(({ path }) => path)];
  const result = spawnSync("git", args, { cwd: root, encoding: "utf8" });
  if (result.status !== 0) throw new Error(`git status failed: ${result.stderr || result.error?.message}`);
  return result.stdout.split("\n").filter(Boolean).map((line) => line.slice(3));
}

export function applySync(updates, root) {
  const local = updates.length ? localChanges(updates, root) : [];
  if (local.length) throw new Error(`Nothing was copied. Commit, move or delete these local files first:\n${local.join("\n")}`);
  for (const { path, files } of updates) {
    const target = join(root, path);
    rmSync(target, { recursive: true, force: true });
    for (const file of files) {
      const destination = join(target, file.path);
      mkdirSync(dirname(destination), { recursive: true });
      writeFileSync(destination, file.bytes);
      chmodSync(destination, FILE_MODES.get(file.mode));
    }
  }
}

/** Identify the content to copy, so that an unchanged proposal is not sent twice. */
export function syncKey(updates) {
  const hash = createHash("sha256");
  for (const { path, files } of updates) {
    for (const file of files) {
      hash.update(JSON.stringify([path, file.path, file.mode, createHash("sha256").update(file.bytes).digest("hex")]));
    }
  }
  return hash.digest("hex").slice(0, 16);
}

/** One line per skill, without repeating a skill that has a support copy too. */
function describe(updates) {
  const bySkill = new Map();
  for (const update of updates) {
    const seen = bySkill.get(update.skill);
    // The support copy can be further behind. Report the published one.
    if (!seen || seen.path.startsWith(".agents/")) bySkill.set(update.skill, update);
  }
  return [...bySkill.values()].map(({ skill, from, to, repository, commit }) => {
    const version = from === to ? `${to || "no version"}, files changed` : `${from || "no version"} to ${to}`;
    return `- \`${skill}\`: ${version} (${repository} \`${commit.slice(0, 7)}\`)`;
  });
}

export function renderSummary({ updates, held }) {
  const lines = [
    "Copies skills that changed in the repository that owns them. These are exact copies, so change a skill in its home repository, not here.",
    "", ...describe(updates), "",
    "The catalogs are regenerated. Nothing merges this pull request automatically.",
  ];
  if (held.length) lines.push("", "Left alone, needs a person:", "", ...held.map(({ skill, reason }) => `- \`${skill}\`: ${reason}`));
  return `${lines.join("\n")}\n`;
}

export function addChangelogEntry(text, updates, date) {
  const heading = "# Changelog\n\n";
  if (!text.startsWith(heading)) throw new Error("docs/CHANGELOG.md does not start with its heading");
  const entry = `## ${date} Skills copied from their home repositories\n\n${describe(updates).join("\n")}\n\n`;
  return heading + entry + text.slice(heading.length);
}

export function main(argv, root) {
  const checkouts = new Map();
  const options = { write: false };
  for (let index = 0; index < argv.length; index += 1) {
    const argument = argv[index];
    if (argument === "--write") { options.write = true; continue; }
    const value = argv[++index];
    if (!value) throw new Error(`${argument} requires a value`);
    if (argument === "--checkout") {
      const separator = value.indexOf("=");
      if (separator < 1) throw new Error("--checkout expects owner/repository=path");
      checkouts.set(normalizeRepository(value.slice(0, separator)), resolve(value.slice(separator + 1)));
    } else if (["--summary", "--paths", "--date"].includes(argument)) options[argument.slice(2)] = value;
    else throw new Error(`Unknown argument: ${argument}`);
  }
  if (!checkouts.size) throw new Error("Pass at least one --checkout owner/repository=path");
  const ledger = JSON.parse(readFileSync(join(root, "docs/skill-surfaces.json"), "utf8"));
  const known = new Set(Object.keys(ledger.repositories).map(normalizeRepository));
  for (const repository of checkouts.keys()) if (!known.has(repository)) throw new Error(`Unknown repository: ${repository}`);
  checkouts.set(normalizeRepository(ledger.registry), root);

  const plan = planSync(ledger, checkouts);
  const { updates, held } = plan;
  for (const line of describe(updates)) console.log(line);
  for (const { skill, reason } of held) console.log(`HELD ${skill}: ${reason}`);
  console.log(updates.length ? `${updates.length} outdated copies. Key ${syncKey(updates)}` : "Every copy matches its home repository.");
  if (options.summary) writeFileSync(options.summary, updates.length ? renderSummary(plan) : "");
  if (options.paths) writeFileSync(options.paths, updates.map(({ path }) => `${path}\0`).join(""));
  if (process.env.GITHUB_OUTPUT) {
    writeFileSync(process.env.GITHUB_OUTPUT, `changed=${updates.length > 0}\nkey=${syncKey(updates)}\n`, { flag: "a" });
  }
  if (options.write && updates.length) {
    applySync(updates, root);
    const changelog = join(root, "docs/CHANGELOG.md");
    const date = options.date ?? new Date().toISOString().slice(0, 10);
    writeFileSync(changelog, addChangelogEntry(readFileSync(changelog, "utf8"), updates, date));
  }
  return 0;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    process.exitCode = main(process.argv.slice(2), resolve(dirname(fileURLToPath(import.meta.url)), ".."));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 2;
  }
}
