import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";

import {
  applyBaseline,
  buildBaseline,
  classifyDifference,
  inspectSurfaces,
  readFrontmatter,
  readPackage,
} from "./check-skill-surfaces.mjs";

function write(root, path, text) {
  mkdirSync(dirname(join(root, path)), { recursive: true });
  writeFileSync(join(root, path), text);
}

function skill(name, { origin = "", body = "Do the work.\n", extra = "" } = {}) {
  const originLine = origin ? `  origin: ${origin}\n` : "";
  return `---\nname: ${name}\ndescription: Example.\nmetadata:\n  version: "1.0.0"\n${originLine}${extra}---\n\n${body}`;
}

const LEDGER = {
  registry: "Example/registry",
  repositories: {
    "Example/registry": {
      owner_surface: "distribution",
      surfaces: [
        { id: "distribution", discover: "family-directories" },
        { id: "support", root: ".agents/skills" },
      ],
    },
    "Example/product": {
      owner_surface: "publication",
      surfaces: [
        { id: "publication", root: "skills" },
        { id: "support", root: ".agents/skills" },
      ],
    },
  },
};

function fixture() {
  const registry = mkdtempSync(join(tmpdir(), "surfaces-registry-"));
  const product = mkdtempSync(join(tmpdir(), "surfaces-product-"));
  write(registry, "tools/FAMILY.md", "# tools\n");
  write(registry, "not-a-family/alpha/SKILL.md", skill("alpha"));
  return { registry, product };
}

function inspect({ registry, product }, withProduct = true) {
  const checkouts = new Map([["example/registry", registry]]);
  if (withProduct) checkouts.set("example/product", product);
  return inspectSurfaces(LEDGER, checkouts);
}

test("frontmatter reader returns the name, the declared origin and the body", () => {
  const parsed = readFrontmatter(skill("alpha", { origin: '"Example/product"' }).replace(/\n/g, "\r\n"));
  assert.equal(parsed.name, "alpha");
  assert.equal(parsed.origin, "Example/product");
  assert.equal(parsed.body, "\nDo the work.\n");
});

test("a copy that matches its registry owner is identical", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha"));
  write(repos.registry, ".agents/skills/alpha/SKILL.md", skill("alpha"));
  const result = inspect(repos);
  assert.equal(result.pairs.length, 1);
  assert.equal(result.pairs[0].difference, "identical");
  assert.equal(result.pairs[0].owner.path, "tools/alpha");
});

test("differences are classified from least to most significant", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha"));
  write(repos.registry, "tools/alpha/references/guide.md", "one\ntwo\n");
  const owner = readPackage(join(repos.registry, "tools/alpha"));

  write(repos.product, "a/SKILL.md", skill("alpha"));
  write(repos.product, "a/references/guide.md", "one\r\ntwo\r\n");
  assert.equal(classifyDifference(owner, readPackage(join(repos.product, "a"))).difference, "eol-only");

  write(repos.product, "b/SKILL.md", skill("alpha", { extra: "  category: tools\n" }));
  write(repos.product, "b/references/guide.md", "one\ntwo\n");
  assert.equal(classifyDifference(owner, readPackage(join(repos.product, "b"))).difference, "frontmatter-only");

  write(repos.product, "c/SKILL.md", skill("alpha", { body: "Do other work.\n" }));
  write(repos.product, "c/references/guide.md", "one\ntwo\n");
  assert.equal(classifyDifference(owner, readPackage(join(repos.product, "c"))).difference, "divergent");

  write(repos.product, "d/SKILL.md", skill("alpha"));
  const missing = classifyDifference(owner, readPackage(join(repos.product, "d")));
  assert.equal(missing.difference, "divergent");
  assert.deepEqual(missing.onlyInOwner, ["references/guide.md"]);
});

test("a declared origin in a sibling repository owns the skill when that repository is inspected", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha", { origin: "example/product" }));
  write(repos.product, "skills/alpha/SKILL.md", skill("alpha", { body: "Newer work.\n" }));

  const stack = inspect(repos);
  assert.equal(stack.pairs.length, 1);
  assert.equal(stack.pairs[0].owner.repository, "Example/product");
  assert.equal(stack.pairs[0].copy.path, "tools/alpha");
  assert.equal(stack.pairs[0].difference, "divergent");

  const registryOnly = inspect(repos, false);
  assert.equal(registryOnly.pairs.length, 0);
  assert.deepEqual(registryOnly.skippedRepositories, ["Example/product"]);
});

test("a declared origin that lacks the package is reported and the registry stays the owner", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha", { origin: "Example/product" }));
  write(repos.product, ".agents/skills/alpha/SKILL.md", skill("alpha", { origin: "Example/product" }));
  const result = inspect(repos);
  assert.equal(result.ownerMissing.length, 1);
  assert.equal(result.pairs[0].owner.repository, "Example/registry");
});

test("unregistered packages and misnamed directories are reported without a comparison", () => {
  const repos = fixture();
  write(repos.product, "skills/beta/SKILL.md", skill("beta"));
  write(repos.product, ".agents/skills/beta copy/SKILL.md", skill("beta"));
  const result = inspect(repos);
  assert.equal(result.pairs.length, 0);
  assert.equal(result.unregistered[0].skill, "beta");
  assert.equal(result.misnamed[0].directory, "beta copy");
});

test("two registry families holding one skill is an ambiguous owner", () => {
  const repos = fixture();
  write(repos.registry, "other/FAMILY.md", "# other\n");
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha"));
  write(repos.registry, "other/alpha/SKILL.md", skill("alpha"));
  assert.equal(inspect(repos).ambiguous.length, 1);
});

test("the baseline tolerates recorded drift, fails new or widened drift, and reports resolved entries", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha"));
  write(repos.registry, ".agents/skills/alpha/SKILL.md", skill("alpha", { extra: "  category: tools\n" }));
  const first = inspect(repos, false);
  const baseline = buildBaseline(first.pairs, { "example/registry": "abc" }, null);
  assert.equal(baseline.entries.length, 1);
  assert.equal(baseline.entries[0].difference, "frontmatter-only");

  let verdict = applyBaseline(first.pairs, baseline, ["example/registry"]);
  assert.deepEqual([verdict.fresh.length, verdict.widened.length, verdict.resolved.length], [0, 0, 0]);
  assert.equal(applyBaseline(first.pairs, null, ["example/registry"]).fresh.length, 1);

  write(repos.registry, ".agents/skills/alpha/SKILL.md", skill("alpha", { body: "Changed.\n" }));
  verdict = applyBaseline(inspect(repos, false).pairs, baseline, ["example/registry"]);
  assert.equal(verdict.widened.length, 1);

  write(repos.registry, ".agents/skills/alpha/SKILL.md", skill("alpha"));
  verdict = applyBaseline(inspect(repos, false).pairs, baseline, ["example/registry"]);
  assert.equal(verdict.resolved.length, 1);
});

test("drift recorded against a sibling owner is not cleared or widened by a registry-only run", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha", { origin: "Example/product" }));
  write(repos.registry, ".agents/skills/alpha/SKILL.md", skill("alpha", { origin: "Example/product" }));
  write(repos.product, "skills/alpha/SKILL.md", skill("alpha", { origin: "Example/product", extra: "  category: tools\n" }));
  const baseline = buildBaseline(inspect(repos).pairs, { "example/registry": "abc", "example/product": "def" }, null);
  assert.equal(baseline.entries.length, 2);

  const verdict = applyBaseline(inspect(repos, false).pairs, baseline, ["example/registry"]);
  assert.deepEqual([verdict.fresh.length, verdict.widened.length, verdict.resolved.length], [0, 0, 0]);
});

test("rewriting the baseline for one repository keeps entries recorded for repositories it did not inspect", () => {
  const previous = {
    commits: { "example/product": "def" },
    entries: [{ key: "alpha|Example/product|skills/alpha", owner: "Example/registry:tools/alpha", difference: "divergent" }],
  };
  const next = buildBaseline([], { "example/registry": "abc" }, previous);
  assert.equal(next.entries.length, 1);
  assert.deepEqual(next.commits, { "example/product": "def", "example/registry": "abc" });
});

test("a registry-only baseline rewrite keeps drift whose recorded owner is an uninspected sibling", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha", { origin: "Example/product" }));
  write(repos.registry, ".agents/skills/alpha/SKILL.md", skill("alpha", { origin: "Example/product", body: "Local edit.\n" }));
  write(repos.product, "skills/alpha/SKILL.md", skill("alpha", { origin: "Example/product", extra: "  category: tools\n" }));
  const full = buildBaseline(inspect(repos).pairs, { "example/registry": "abc", "example/product": "def" }, null);
  assert.equal(full.entries.length, 2);

  const rewritten = buildBaseline(inspect(repos, false).pairs, { "example/registry": "xyz" }, full);
  assert.deepEqual(rewritten.entries, full.entries);
  assert.equal(rewritten.commits["example/product"], "def");

  const stack = applyBaseline(inspect(repos).pairs, rewritten, ["example/registry", "example/product"]);
  assert.deepEqual([stack.fresh.length, stack.widened.length], [0, 0]);
});

test("a full rewrite drops an entry once its copy matches the owner", () => {
  const repos = fixture();
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha", { origin: "Example/product" }));
  write(repos.product, "skills/alpha/SKILL.md", skill("alpha", { origin: "Example/product", body: "Newer.\n" }));
  const commits = { "example/registry": "abc", "example/product": "def" };
  const before = buildBaseline(inspect(repos).pairs, commits, null);
  assert.equal(before.entries.length, 1);
  write(repos.registry, "tools/alpha/SKILL.md", skill("alpha", { origin: "Example/product", body: "Newer.\n" }));
  assert.equal(buildBaseline(inspect(repos).pairs, commits, before).entries.length, 0);
});
