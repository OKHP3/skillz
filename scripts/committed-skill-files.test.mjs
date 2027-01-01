import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";

import { readCommittedSurfaces } from "./committed-skill-files.mjs";
import { main, readPackage } from "./check-skill-surfaces.mjs";

function git(directory, ...args) {
  return execFileSync("git", args, { cwd: directory, encoding: "utf8", windowsHide: true }).trim();
}

function write(directory, path, contents) {
  const target = join(directory, ...path.split("/"));
  mkdirSync(join(target, ".."), { recursive: true });
  writeFileSync(target, contents);
}

function fixture() {
  const directory = mkdtempSync(join(tmpdir(), "committed-skill-files-"));
  git(directory, "init", "--quiet");
  git(directory, "config", "user.name", "Skill surface test");
  git(directory, "config", "user.email", "skill-surface-test@example.invalid");
  git(directory, "config", "core.autocrlf", "false");

  write(directory, "process-capture/FAMILY.md", "# Process capture\n");
  write(directory, "process-capture/alpha/SKILL.md", "---\nname: alpha\n---\nCommitted instructions.\n");
  write(directory, "process-capture/alpha/reference.md", Buffer.from([0, 255, 13, 10, 65]));
  write(directory, "process-capture/alpha/nested/SKILL.md", "---\nname: nested\n---\nNested package stays inside alpha.\n");
  write(directory, "process-capture/alpha/node_modules/hidden/SKILL.md", "ignored\n");
  write(directory, "process-capture/beta/SKILL.md", "---\nname: beta\n---\nBeta.\n");
  write(directory, ".agents/skills/local/SKILL.md", "---\nname: local\n---\nSupport package.\n");
  write(directory, "skills.md", "A sibling file sorts before the skills/ directory.\n");
  write(directory, "skills/root-package/SKILL.md", "---\nname: root-package\n---\nPublication package.\n");
  git(directory, "add", "-A");
  git(directory, "update-index", "--chmod=+x", "process-capture/alpha/reference.md");

  const linkObject = execFileSync("git", ["hash-object", "-w", "--stdin"], {
    cwd: directory,
    input: Buffer.from("elsewhere/SKILL.md"),
    encoding: "utf8",
    windowsHide: true,
  }).trim();
  git(directory, "update-index", "--add", "--cacheinfo", `120000,${linkObject},skills/linked/SKILL.md`);
  git(directory, "update-index", "--add", "--cacheinfo", `120000,${linkObject},process-capture/alpha/reference-link`);
  git(directory, "commit", "--quiet", "-m", "fixture");
  return directory;
}

test("reads sorted package files from the commit, with family discovery, skip rules, bytes, and modes", () => {
  const directory = fixture();
  try {
    const committed = readCommittedSurfaces(directory, [
      { id: "distribution", discover: "family-directories" },
      { id: "support", root: ".agents/skills" },
      { id: "publication", root: "skills" },
    ]);

    assert.match(committed.commit, /^(?:[a-f0-9]{40}|[a-f0-9]{64})$/i);
    assert.deepEqual(committed.packages.map(({ surface, path }) => `${surface}:${path}`), [
      "support:.agents/skills/local",
      "distribution:process-capture/alpha",
      "distribution:process-capture/beta",
      "publication:skills/root-package",
    ]);

    const alpha = committed.packages.find((pkg) => pkg.path === "process-capture/alpha");
    assert.deepEqual(alpha.files.map((file) => file.path), ["SKILL.md", "nested/SKILL.md", "reference-link", "reference.md"]);
    assert.equal(alpha.files.find((file) => file.path === "reference-link").bytes.toString(), "elsewhere/SKILL.md");
    assert.equal(alpha.files.find((file) => file.path === "reference-link").mode, "120000");
    assert.deepEqual(alpha.files.find((file) => file.path === "reference.md").bytes, Buffer.from([0, 255, 13, 10, 65]));
    assert.equal(alpha.files.find((file) => file.path === "reference.md").mode, "100755");
    assert.equal(committed.packages.some((pkg) => pkg.path === "skills/linked"), false);

    write(directory, "process-capture/alpha/SKILL.md", "Uncommitted replacement.\n");
    const reread = readCommittedSurfaces(directory, [{ id: "distribution", discover: "family-directories" }]);
    assert.equal(reread.packages[0].files.find((file) => file.path === "SKILL.md").bytes.toString(), "---\nname: alpha\n---\nCommitted instructions.\n");
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("a skill at the explicit root stops nested skill discovery", () => {
  const directory = mkdtempSync(join(tmpdir(), "committed-skill-files-root-"));
  try {
    git(directory, "init", "--quiet");
    git(directory, "config", "user.name", "Skill surface test");
    git(directory, "config", "user.email", "skill-surface-test@example.invalid");
    git(directory, "config", "core.autocrlf", "false");
    write(directory, "SKILL.md", "---\nname: root\n---\nRoot package.\n");
    write(directory, "nested/SKILL.md", "---\nname: nested\n---\nNested package.\n");
    git(directory, "add", "-A");
    git(directory, "commit", "--quiet", "-m", "root package fixture");

    const result = readCommittedSurfaces(directory, [{ id: "root", root: "." }]);
    assert.deepEqual(result.packages.map((pkg) => pkg.path), [""]);
    assert.ok(result.packages[0].files.some((file) => file.path === "nested/SKILL.md"));
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("refuses a committed submodule inside a skill package", () => {
  const directory = fixture();
  try {
    const commit = git(directory, "rev-parse", "HEAD");
    git(directory, "update-index", "--add", "--cacheinfo", `160000,${commit},process-capture/alpha/submodule`);
    git(directory, "commit", "--quiet", "-m", "add submodule entry");
    assert.throws(
      () => readCommittedSurfaces(directory, [{ id: "distribution", discover: "family-directories" }]),
      /contains a Git submodule: process-capture\/alpha\/submodule/,
    );
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("accepts an explicit committed revision and rejects bad revisions and unsafe roots", () => {
  const directory = fixture();
  try {
    const head = git(directory, "rev-parse", "HEAD");
    const result = readCommittedSurfaces(directory, [{ id: "publication", root: "skills" }], head);
    assert.equal(result.commit, head);
    assert.throws(() => readCommittedSurfaces(directory, [], "does-not-exist"), /Git rev-parse failed/);
    assert.throws(() => readCommittedSurfaces(directory, [], "--help"), /revision must be/);
    assert.throws(() => readCommittedSurfaces(directory, [{ id: "unsafe", root: "../outside" }]), /unsafe root/);
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("committed reconciliation checks modes and refuses to add new baseline entries", (t) => {
  const directory = fixture();
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  const baseline = join(directory, "docs/skill-surfaces.baseline.json");
  const ledger = {
    registry: "Example/registry",
    repositories: {
      "Example/registry": {
        owner_surface: "distribution",
        surfaces: [
          { id: "distribution", discover: "family-directories" },
          { id: "publication", root: "skills" },
        ],
      },
    },
  };
  write(directory, "docs/skill-surfaces.json", JSON.stringify(ledger));
  write(directory, "docs/skill-surfaces.baseline.json", '{"entries":[]}');
  const target = "skills/beta/SKILL.md";
  write(directory, target, readFileSync(join(directory, "process-capture/beta/SKILL.md")));
  git(directory, "add", target);
  git(directory, "update-index", "--chmod=+x", target);
  git(directory, "commit", "--quiet", "-m", "different mode");
  const verify = ["--committed", "--verify-mirror", "Example/registry:skills/beta"];
  const update = ["--committed", "--write-baseline"];
  assert.equal(main(update, directory), 1);
  assert.equal(readFileSync(baseline, "utf8"), '{"entries":[]}');

  const recorded = {
    key: "beta|Example/registry|skills/beta",
    owner: "Example/registry:process-capture/beta",
    difference: "divergent",
  };
  write(directory, "docs/skill-surfaces.baseline.json", JSON.stringify({ entries: [recorded] }));
  assert.equal(main(["--committed"], directory), 0);
  assert.equal(main(verify, directory), 1);
  git(directory, "update-index", "--chmod=-x", target);
  git(directory, "commit", "--quiet", "-m", "match owner mode");
  assert.equal(main(verify, directory), 0);
  assert.equal(main([...update, "--strict"], directory), 0);
  const updated = JSON.parse(readFileSync(baseline, "utf8"));
  assert.deepEqual(updated.entries, []);
  assert.equal(updated.commits["example/registry"], git(directory, "rev-parse", "HEAD"));
});

test("the plugin icon is not compared, and any other missing file is", (t) => {
  const directory = fixture();
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  write(directory, "skills/gamma/SKILL.md", "---\nname: gamma\n---\n");
  write(directory, "skills/gamma/.claude-plugin/icon.png", "picture");
  write(directory, "skills/gamma/.claude-plugin/plugin.json", "{}");
  write(directory, "skills/gamma/assets/icon.png", "picture");
  git(directory, "add", "--force", ".");
  git(directory, "commit", "--quiet", "-m", "gamma");
  const expected = [".claude-plugin/plugin.json", "SKILL.md", "assets/icon.png"];
  const [committed] = readCommittedSurfaces(directory, [{ id: "one", root: "skills/gamma" }]).packages;
  assert.deepEqual(committed.files.map(({ path }) => path), expected);
  assert.deepEqual([...readPackage(join(directory, "skills/gamma")).files.keys()], expected);
});
