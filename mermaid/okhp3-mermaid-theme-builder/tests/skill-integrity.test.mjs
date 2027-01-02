/**
 * skill-integrity.test.mjs
 * Validates the SKILL.md file: frontmatter parseable, required fields present,
 * referenced files exist, no stale version references remain.
 * Run with: node --test tests/skill-integrity.test.mjs
 */

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const skillRoot = join(__dirname, "..");
const skillMdPath = join(skillRoot, "SKILL.md");

function parseSkillFrontmatter(content) {
  const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!match) return null;
  return match[1];
}

function extractYamlField(frontmatter, key) {
  const patterns = [
    new RegExp("^" + key + ':\\s*"([^"]+)"', "m"),
    new RegExp("^" + key + ":\\s*'([^']+)'", "m"),
    new RegExp("^" + key + ":\\s*(.+)$", "m"),
  ];
  for (const re of patterns) {
    const m = frontmatter.match(re);
    if (m) return m[1].trim();
  }
  return null;
}

const skillContent = readFileSync(skillMdPath, "utf8");
const frontmatter = parseSkillFrontmatter(skillContent);

// Frontmatter structure follows the portable Agent Skills format.

test("SKILL.md contains a frontmatter block", () => {
  assert.ok(frontmatter !== null, "Expected --- frontmatter --- block at top of SKILL.md");
});

test("frontmatter contains name field", () => {
  const name = extractYamlField(frontmatter, "name");
  assert.ok(name && name.length > 0, "Missing 'name' in frontmatter");
});

test("frontmatter name is correct", () => {
  const name = extractYamlField(frontmatter, "name");
  assert.equal(name, "okhp3-mermaid-theme-builder");
});

test("frontmatter contains license field", () => {
  assert.ok(frontmatter.match(/^license:/m), "Missing 'license' in frontmatter");
});

test("frontmatter contains portable metadata block", () => {
  assert.ok(
    frontmatter.includes("metadata:") && frontmatter.includes('version: "0.7.9"'),
    "Frontmatter must contain portable metadata with the current version"
  );
});

test("frontmatter does not contain unsupported top-level fields", () => {
  const allowed = new Set([
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
  ]);
  for (const line of frontmatter.split("\n")) {
    const match = line.match(/^([A-Za-z0-9_-]+):/);
    if (match) assert.ok(allowed.has(match[1]), "Unsupported top-level field: " + match[1]);
  }
});

// Version alignment

test("skill version is not stale 0.3.0", () => {
  assert.ok(
    !skillContent.includes('"0.3.0"') &&
      !skillContent.includes("'0.3.0'") &&
      !skillContent.includes("version: 0.3.0"),
    "Stale version '0.3.0' found in SKILL.md - update to current version"
  );
});

test("skill version is 0.7.9", () => {
  assert.ok(
    skillContent.includes('"0.7.9"') || skillContent.includes("version: 0.7.9"),
    "Expected version '0.7.9' in SKILL.md frontmatter"
  );
});

// ── Required content sections ─────────────────────────────────────────────

test("the plugin manifest has the version of the skill", () => {
  const manifest = JSON.parse(
    readFileSync(join(skillRoot, ".claude-plugin", "plugin.json"), "utf8")
  );
  assert.ok(frontmatter.includes('version: "' + manifest.version + '"'), manifest.version);
});

test("SKILL.md contains 'When to use' section", () => {
  assert.ok(skillContent.includes("## When to use"), "Missing '## When to use' section");
});

test("SKILL.md contains 'When NOT to use' section", () => {
  assert.ok(skillContent.includes("## When NOT to use"), "Missing '## When NOT to use' section");
});

test("SKILL.md contains workflow, output mode, security and example sections", () => {
  for (const heading of [
    "## 6-step workflow",
    "## Output modes",
    "## Security and privacy",
    "## Worked examples",
  ]) {
    assert.ok(skillContent.includes(heading), "Missing '" + heading + "'");
  }
});

test("SKILL.md stays small enough to load into context", () => {
  assert.ok(Buffer.byteLength(skillContent) < 14 * 1024);
});

test("SKILL.md keeps the safety rules", () => {
  assert.match(skillContent, /untrusted data/);
  assert.match(skillContent, /destructive actions need an explicit user request/);
});

test("SKILL.md documents Format A output mode", () => {
  assert.ok(skillContent.includes("Format A"), "Missing Format A in Output Modes");
});

test("SKILL.md documents Format B output mode", () => {
  assert.ok(skillContent.includes("Format B"), "Missing Format B in Output Modes");
});

test("SKILL.md documents Format C output mode", () => {
  assert.ok(skillContent.includes("Format C"), "Missing Format C in Output Modes");
});

test("SKILL.md documents Format F (renderer compatibility notes)", () => {
  assert.ok(
    skillContent.includes("Format F"),
    "Missing Format F (Renderer Compatibility Notes) in Output Modes"
  );
});

// ── look API (Mermaid 13) ──────────────────────────────────────────

test("SKILL.md documents the look parameter", () => {
  assert.ok(
    skillContent.includes("look parameter") || skillContent.includes('"look"'),
    "Missing look parameter documentation in SKILL.md"
  );
});

test("SKILL.md documents neo look value", () => {
  assert.ok(
    skillContent.includes('"look": "neo"') || skillContent.includes("neo"),
    "Missing 'neo' look value"
  );
});

test("SKILL.md documents handDrawn look value", () => {
  assert.ok(
    skillContent.includes("handDrawn") || skillContent.includes("Hand-Drawn"),
    "Missing 'handDrawn' look value documentation"
  );
});

test("SKILL.md includes a look validation rule", () => {
  assert.ok(
    skillContent.includes("look parameter is requested") || skillContent.includes("look.*renderer"),
    "The rules must include look parameter renderer validation rule"
  );
});

// ── References ─────────────────────────────────────────────────────────────

test("references/palette-registry.md exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "references/palette-registry.md")),
    "references/palette-registry.md not found"
  );
});

test("references/mermaid-theme-variables.md exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "references/mermaid-theme-variables.md")),
    "references/mermaid-theme-variables.md not found"
  );
});

test("references/renderer-profiles.md exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "references/renderer-profiles.md")),
    "references/renderer-profiles.md not found"
  );
});

test("references/output-format-contract.md exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "references/output-format-contract.md")),
    "references/output-format-contract.md not found"
  );
});

test("references/prompt-scaffold-patterns.md exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "references/prompt-scaffold-patterns.md")),
    "references/prompt-scaffold-patterns.md not found"
  );
});

test("references/scope-firewall.md exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "references/scope-firewall.md")),
    "references/scope-firewall.md not found"
  );
});

test("assets/palettes.json exists", () => {
  assert.ok(existsSync(join(skillRoot, "assets/palettes.json")), "assets/palettes.json not found");
});

test("assets/renderer-profiles.json exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "assets/renderer-profiles.json")),
    "assets/renderer-profiles.json not found"
  );
});

test("assets/theme-variable-map.json exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "assets/theme-variable-map.json")),
    "assets/theme-variable-map.json not found"
  );
});

test("assets/fixtures/er-basic.mmd exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "assets/fixtures/er-basic.mmd")),
    "assets/fixtures/er-basic.mmd not found - required fixture file"
  );
});

test("assets/fixtures/flowchart-basic.mmd exists", () => {
  assert.ok(
    existsSync(join(skillRoot, "assets/fixtures/flowchart-basic.mmd")),
    "assets/fixtures/flowchart-basic.mmd not found"
  );
});

// ── Asset validity ─────────────────────────────────────────────────────────

test("assets/palettes.json is valid JSON", () => {
  const raw = readFileSync(join(skillRoot, "assets/palettes.json"), "utf8");
  assert.doesNotThrow(() => JSON.parse(raw), "assets/palettes.json is not valid JSON");
});

test("assets/palettes.json contains all 7 canonical palette IDs", () => {
  const palettes = JSON.parse(readFileSync(join(skillRoot, "assets/palettes.json"), "utf8"));
  const paletteIds = Array.isArray(palettes) ? palettes.map((p) => p.id) : Object.keys(palettes);
  const expected = [
    "overkill-hill",
    "askjamie",
    "glee-fully",
    "ocean-depth",
    "forest-sage",
    "slate-ember",
    "violet-mist",
  ];
  for (const id of expected) {
    assert.ok(paletteIds.includes(id), "Palette '" + id + "' missing from assets/palettes.json");
  }
});

test("assets/renderer-profiles.json is valid JSON", () => {
  const raw = readFileSync(join(skillRoot, "assets/renderer-profiles.json"), "utf8");
  assert.doesNotThrow(() => JSON.parse(raw), "assets/renderer-profiles.json is not valid JSON");
});

test("assets/renderer-profiles.json every renderer has lookSupport field", () => {
  const profiles = JSON.parse(
    readFileSync(join(skillRoot, "assets/renderer-profiles.json"), "utf8")
  );
  const list = Array.isArray(profiles) ? profiles : Object.values(profiles);
  for (const profile of list) {
    assert.ok(
      Array.isArray(profile.lookSupport),
      "Renderer '" + profile.id + "' is missing lookSupport array in renderer-profiles.json"
    );
  }
});

test("assets/renderer-profiles.json contains all 8 renderer IDs", () => {
  const profiles = JSON.parse(
    readFileSync(join(skillRoot, "assets/renderer-profiles.json"), "utf8")
  );
  const ids = Array.isArray(profiles) ? profiles.map((r) => r.id) : Object.keys(profiles);
  const expected = [
    "mermaid-live",
    "github",
    "gitlab",
    "notion",
    "obsidian",
    "confluence",
    "cli",
    "m365-loop",
  ];
  for (const id of expected) {
    assert.ok(ids.includes(id), "Renderer '" + id + "' missing from assets/renderer-profiles.json");
  }
});

// ── Rules for the result ─────────────────────────────────────────────

test("SKILL.md rules include theme:base rule", () => {
  assert.ok(
    skillContent.includes('"theme": "base"') || skillContent.includes("theme.*base.*required"),
    "The rules must enforce theme:base"
  );
});

test("SKILL.md rules forbid hallucinated themeVariable names", () => {
  assert.ok(
    skillContent.includes("Never invent themeVariable") || skillContent.includes("hallucinated"),
    "The rules must forbid hallucinated themeVariable names"
  );
});

// ── Scope firewall ─────────────────────────────────────────────────────────

test("SKILL.md references scope-firewall.md", () => {
  assert.ok(
    skillContent.includes("scope-firewall.md"),
    "SKILL.md must reference references/scope-firewall.md"
  );
});

// ── Renderer caveat language ───────────────────────────────────────────────

test("SKILL.md mentions GitHub renderer by name", () => {
  assert.ok(skillContent.includes("GitHub"), "Missing GitHub renderer reference");
});

test("SKILL.md mentions Notion renderer by name", () => {
  assert.ok(skillContent.includes("Notion"), "Missing Notion renderer reference");
});

test("SKILL.md mentions Confluence renderer by name", () => {
  assert.ok(skillContent.includes("Confluence"), "Missing Confluence renderer reference");
});

test("SKILL.md includes privacy/local-only statement", () => {
  assert.ok(
    skillContent.includes("no external network") ||
      skillContent.includes("No external network") ||
      skillContent.includes("local"),
    "Missing local/no-external-network privacy statement"
  );
});
