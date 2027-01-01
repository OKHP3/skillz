import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test, { afterEach } from "node:test";

import { addChangelogEntry, applySync, isOlder, main, planSync, renderSummary, syncKey } from "./sync-owned-skills.mjs";

const LEDGER = {
  registry: "Example/registry",
  repositories: {
    "Example/registry": { owner_surface: "distribution", surfaces: [{ id: "distribution", discover: "family-directories" }, { id: "support", root: ".agents/skills" }] },
    "Example/product": { owner_surface: "publication", surfaces: [{ id: "publication", root: "skills" }] },
  },
};

const temporaryRoots = [];
afterEach(() => {
  for (const root of temporaryRoots.splice(0)) rmSync(root, { recursive: true, force: true });
});

function write(root, path, text) {
  mkdirSync(dirname(join(root, path)), { recursive: true });
  writeFileSync(join(root, path), text);
}

function git(root, ...args) {
  const result = spawnSync("git", ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", ...args], { cwd: root, encoding: "utf8" });
  assert.equal(result.status, 0, result.stderr);
}

function commit(root) {
  git(root, "add", "-Af");
  git(root, "commit", "-qm", "test");
}

const skill = (name, version, origin = "example/product") =>
  `---\nname: ${name}\ndescription: Example.\nmetadata:\n  version: "${version}"\n  origin: ${origin}\n---\n\nVersion ${version}\n`;

/** alpha is outdated here, in two places. beta belongs to the registry and must never change. */
function fixture({ here = "1.0.0", home = "1.1.0" } = {}) {
  const [registry, product] = ["registry", "product"].map((name) => mkdtempSync(join(tmpdir(), `sync-${name}-`)));
  temporaryRoots.push(registry, product);
  write(registry, "docs/skill-surfaces.json", JSON.stringify(LEDGER));
  write(registry, "docs/CHANGELOG.md", "# Changelog\n\n## Older\n");
  write(registry, "tools/FAMILY.md", "# tools\n");
  for (const root of ["tools", ".agents/skills"]) {
    write(registry, `${root}/alpha/SKILL.md`, skill("alpha", here));
    write(registry, `${root}/alpha/old.md`, "gone at home\n");
  }
  write(registry, "tools/beta/SKILL.md", skill("beta", "1.0.0", "example/registry"));
  write(product, "skills/alpha/SKILL.md", skill("alpha", home));
  write(product, "skills/alpha/scripts/run.sh", "#!/bin/sh\n");
  chmodSync(join(product, "skills/alpha/scripts/run.sh"), 0o755);
  write(product, "skills/beta/SKILL.md", skill("beta", "9.0.0"));
  for (const root of [registry, product]) {
    git(root, "init", "-q");
    commit(root);
  }
  return { registry, product, checkouts: new Map([["example/registry", registry], ["example/product", product]]) };
}

test("local work in any outdated package stops the whole copy", () => {
  const changes = {
    edited: (root) => write(root, "tools/alpha/SKILL.md", "my edit\n"),
    untracked: (root) => write(root, "tools/alpha/notes.md", "my notes\n"),
    ignored: (root) => { write(root, ".gitignore", "*.local\n"); write(root, "tools/alpha/draft.local", "my draft\n"); },
  };
  for (const [kind, change] of Object.entries(changes)) {
    const { registry, checkouts } = fixture();
    change(registry);
    const { updates } = planSync(LEDGER, checkouts);
    assert.throws(() => applySync(updates, registry), /Nothing was copied[\s\S]*tools\/alpha/, kind);
    for (const path of ["tools/alpha", ".agents/skills/alpha"]) assert.ok(existsSync(join(registry, path, "old.md")), kind);
  }
});

test("outdated copies become exact copies, and registry skills stay", () => {
  const { registry, checkouts } = fixture();
  const { updates, held } = planSync(LEDGER, checkouts);
  assert.deepEqual(updates.map(({ path, from, to }) => [path, from, to]).sort(), [
    [".agents/skills/alpha", "1.0.0", "1.1.0"], ["tools/alpha", "1.0.0", "1.1.0"]]);
  assert.deepEqual(held, []);
  applySync(updates, registry);
  for (const path of ["tools/alpha", ".agents/skills/alpha"]) {
    assert.match(readFileSync(join(registry, path, "SKILL.md"), "utf8"), /Version 1\.1\.0/);
    assert.equal(existsSync(join(registry, path, "old.md")), false);
    assert.equal(statSync(join(registry, path, "scripts/run.sh")).mode & 0o777, 0o755);
  }
  commit(registry);
  assert.deepEqual(planSync(LEDGER, checkouts).updates, []);
  assert.match(readFileSync(join(registry, "tools/beta/SKILL.md"), "utf8"), /Version 1\.0\.0/);
});

test("uncommitted files in the home repository are ignored", () => {
  const { product, checkouts } = fixture();
  write(product, "skills/alpha/SKILL.md", skill("alpha", "7.0.0"));
  write(product, "skills/alpha/draft.md", "not committed\n");
  const [update] = planSync(LEDGER, checkouts).updates;
  assert.equal(update.to, "1.1.0");
  assert.equal(update.files.some(({ path }) => path === "draft.md"), false);
});

test("a newer copy here is held for a person", () => {
  const { checkouts } = fixture({ here: "1.10.0", home: "1.9.0" });
  const { updates, held } = planSync(LEDGER, checkouts);
  assert.deepEqual(updates, []);
  assert.match(held[0].reason, /1\.10\.0, newer than 1\.9\.0/);
});

test("a symbolic link is never copied", () => {
  const { product, checkouts } = fixture();
  symlinkSync("/etc/hostname", join(product, "skills/alpha/link.md"));
  commit(product);
  const { updates, held } = planSync(LEDGER, checkouts);
  assert.deepEqual(updates, []);
  assert.match(held[0].reason, /link\.md is not a regular file/);
});

test("a skill removed at home is held, not deleted here", () => {
  const { product, checkouts } = fixture();
  rmSync(join(product, "skills/alpha"), { recursive: true });
  commit(product);
  const { updates, held } = planSync(LEDGER, checkouts);
  assert.deepEqual(updates, []);
  assert.match(held[0].reason, /no longer has this skill/);
});

test("versions compare by number", () => {
  assert.equal(isOlder("1.9.0", "1.10.0"), true);
  assert.equal(isOlder("1.10.0", "1.9.0"), false);
  assert.equal(isOlder("1.0.0", "1.0.0"), false);
  assert.equal(isOlder("", "1.0.0"), false);
});

test("the key follows the content, and the text names each skill once", () => {
  const first = fixture();
  const plan = planSync(LEDGER, first.checkouts);
  const key = syncKey(plan.updates);
  assert.equal(syncKey(planSync(LEDGER, first.checkouts).updates), key);
  write(first.product, "skills/alpha/extra.md", "new\n");
  commit(first.product);
  assert.notEqual(syncKey(planSync(LEDGER, first.checkouts).updates), key);
  assert.equal(renderSummary(plan).match(/`alpha`: 1\.0\.0 to 1\.1\.0/g).length, 1);
  const changelog = addChangelogEntry("# Changelog\n\n## Older\n", plan.updates, "2027-01-01");
  assert.match(changelog, /^# Changelog\n\n## 2027-01-01 [\s\S]*`alpha`[\s\S]*## Older\n$/);
});

test("the command writes only with --write", () => {
  const { registry, product } = fixture();
  const log = console.log;
  console.log = () => {};
  try {
    const args = ["--checkout", `Example/product=${product}`, "--summary", join(product, "summary.md"), "--paths", join(product, "paths")];
    assert.equal(main(args, registry), 0);
    assert.match(readFileSync(join(registry, "tools/alpha/SKILL.md"), "utf8"), /Version 1\.0\.0/);
    assert.equal(main([...args, "--write", "--date", "2027-01-01"], registry), 0);
  } finally {
    console.log = log;
  }
  assert.match(readFileSync(join(registry, "tools/alpha/SKILL.md"), "utf8"), /Version 1\.1\.0/);
  assert.match(readFileSync(join(registry, "docs/CHANGELOG.md"), "utf8"), /2027-01-01/);
  assert.deepEqual(readFileSync(join(product, "paths"), "utf8").split("\0").filter(Boolean).sort(), [".agents/skills/alpha", "tools/alpha"]);
  assert.throws(() => main(["--checkout", `Example/other=${product}`], registry), /Unknown repository/);
});
