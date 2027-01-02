import { after, test } from "node:test";
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { applyTheme } from "../scripts/apply-theme.mjs";
import { createGovernanceProfile, profileToPortableJson } from "../scripts/lib/theme-core.mjs";
import { builtinTheme } from "../scripts/lib/theme.mjs";
import { runCli } from "./run-cli.mjs";

const script = join(dirname(fileURLToPath(import.meta.url)), "..", "scripts", "check-drift.mjs");
const temporary = [];
after(() => temporary.forEach((path) => rmSync(path, { recursive: true, force: true })));

function folder(files = {}) {
  const root = mkdtempSync(join(tmpdir(), "drift-"));
  temporary.push(root);
  for (const [name, content] of Object.entries(files)) {
    mkdirSync(dirname(join(root, name)), { recursive: true });
    writeFileSync(join(root, name), content);
  }
  return root;
}

const run = (cwd, ...args) => runCli(script, args, cwd);

async function check(cwd, ...args) {
  const result = await run(cwd, "--theme", "ocean-depth", "--json", ...args);
  return { code: result.status, ...JSON.parse(result.stdout) };
}

const read = (root, name) => readFileSync(join(root, name), "utf8");
const PLAIN = "flowchart TD\n  A --> B";
const themed = (code = PLAIN, id = "ocean-depth", options) => applyTheme(code, id, options);
const fence = (code) => "```mermaid\n" + code + "\n```\n";
const FENCES = readFileSync(new URL("./fixtures/fences.md", import.meta.url), "utf8").replace(
  /\r\n/g,
  "\n"
);

test("reports each status with file, line and family", async () => {
  const root = folder({
    "a.md": [
      "# Title",
      "",
      fence(themed()),
      fence(PLAIN),
      fence(themed("sequenceDiagram\n  A->>B: Hi", "forest-sage")),
      fence('%%{init: {"theme": "base" "look": "neo"}}%%\n' + PLAIN),
    ].join("\n"),
  });
  const { code, results, summary } = await check(root, ".");
  assert.equal(code, 1);
  assert.deepEqual(
    results.map((r) => r.status),
    ["matches", "no-theme", "different-theme", "unreadable-settings"]
  );
  assert.equal(results[0].line, 3);
  assert.equal(results[0].file, "a.md");
  assert.equal(results[2].family, "sequenceDiagram");
  const primary = results[2].differences.find((d) => d.variable === "themeVariables.primaryColor");
  assert.equal(primary.expected, "#1a4f8a");
  assert.equal(primary.actual, "#1a5c38");
  assert.equal(summary.diagrams, 4);

  const text = await run(root, "--theme", "ocean-depth", ".");
  assert.match(text.stdout, /a\.md:3 {2}flowchart {2}matches/);
  assert.match(text.stdout, /expected \S+, actual \S+/);
  assert.match(
    text.stdout.trim().split("\n").at(-1),
    /^4 diagrams in 1 file: 1 match, 1 no theme, 1 different theme, 1 unreadable settings, 0 fixed\.$/
  );
});

test("format, key order, color spelling, comments and author settings are not drift", async () => {
  const init = themed();
  const variables = JSON.parse(init.match(/"themeVariables": (\{[^}]*\})/)[1]);
  const font = init.match(/"fontFamily": "([^"]*)"/)[1];
  const yaml = Object.entries(variables)
    .reverse()
    .map(
      ([key, value]) =>
        "    " + key + ": '" + (value.startsWith("#") ? value.toUpperCase() : value) + "'"
    )
    .join("\n");
  const root = folder({
    "front.mmd":
      "---\ntitle: Mine\nconfig:\n  themeVariables:\n" +
      yaml +
      '\n  theme: base\n  fontFamily: "' +
      font +
      '"\n  layout: elk\n  flowchart:\n    curve: linear\n---\n%% a note\n' +
      PLAIN +
      "\n",
  });
  const { code, results } = await check(root, ".");
  assert.deepEqual(results[0].differences, []);
  assert.equal(code, 0);
});

test("a fix keeps the diagram when an old directive sits inside a comment", async () => {
  const note = '%% old: %%{init: {"theme": "dark"}}%%';
  const root = folder({ "a.mmd": note + "\n" + PLAIN + "\n" });
  assert.equal((await check(root, "--fix", ".")).results[0].fixed, true);
  const { code, results } = await check(root, ".");
  assert.equal(code, 0);
  assert.equal(results[0].family, "flowchart");
  assert.match(read(root, "a.mmd"), /flowchart TD\n {2}A --> B\n$/);
});

test("an extra variable or a per-diagram override is drift", async () => {
  const extra = themed().replace(
    '"themeVariables": {',
    '"themeVariables": {"textColor": "#000000", '
  );
  const scoped = themed().replace(
    '"themeVariables"',
    '"flowchart": {"theme": "dark"}, "themeVariables"'
  );
  const { results } = await check(folder({ "a.mmd": extra, "b.mmd": scoped }), ".");
  assert.deepEqual(
    results.map((r) => r.differences.map((d) => d.variable)),
    [["themeVariables.textColor"], ["flowchart.theme"]]
  );
});

test("finds tilde, indented list, blockquote and colon fences and skips examples", async () => {
  const root = folder({
    "a.md": FENCES,
    "node_modules/x.md": fence(PLAIN),
    ".hidden/x.md": fence(PLAIN),
    "notes.txt": fence(PLAIN),
  });
  const { results } = await check(root, ".");
  assert.deepEqual(
    results.map((r) => [r.file, r.line, r.family]),
    [
      ["a.md", 1, "flowchart"],
      ["a.md", 7, "flowchart"],
      ["a.md", 11, "pie"],
      ["a.md", 15, "flowchart"],
    ]
  );
  assert.equal((await check(root, "--fix", ".")).code, 0);
  const fixed = read(root, "a.md");
  assert.match(fixed, /\n {4}%%\{init:[^\n]+\n {4}flowchart LR\n {6}C --> D\n/);
  assert.match(fixed, /\n> %%\{init:[^\n]+\n> pie\n> {3}"a": 1\n/);
  // Only the directives are new. Every fence and every example is as it was.
  assert.equal(fixed.match(/%%\{init:/g).length, 4);
  assert.equal(fixed.replace(/^.*%%\{init:.*\n/gm, ""), FENCES);
});

test("--fix keeps every other byte and a second run changes nothing", async () => {
  const block = fence("flowchart TD\n  A --> B   \n").replace(/^(?=.)/gm, "   ");
  const before = ("\uFEFF# Title  \n\n1. step\n\n" + block + "\ntail\t\n").replace(/\n/g, "\r\n");
  assert.ok(before.includes("     A --> B   \r\n\r\n   "));
  const good = fence(themed());
  const root = folder({ "a.md": before, "b.md": good, "c.mmd": PLAIN });
  const first = await check(root, "--fix", ".");
  assert.equal(first.code, 0);
  assert.equal(first.summary.fixed, 2);

  const after = read(root, "a.md");
  const directive = after.match(/   %%\{init:[^\r\n]+\r\n/)[0];
  assert.equal(after.replace(directive, ""), before);
  assert.equal(read(root, "b.md"), good);
  assert.ok(!read(root, "c.mmd").endsWith("\n"));

  const again = await check(root, "--fix", ".");
  assert.equal(again.summary.fixed, 0);
  assert.equal(read(root, "a.md"), after);
  assert.equal((await check(root, ".")).code, 0);
});

test("--fix replaces a drifted theme and keeps the title, layout and format", async () => {
  const source = "---\ntitle: Mine\nconfig:\n  theme: forest\n  layout: elk\n---\n" + PLAIN + "\n";
  const root = folder({ "a.mmd": source });
  assert.equal((await check(root, "--fix", "a.mmd")).code, 0);
  const after = read(root, "a.mmd");
  assert.match(after, /^---\ntitle: Mine\nconfig:\n {2}theme: base\n/);
  assert.match(after, /\n {2}layout: elk\n/);
  assert.ok(!after.includes("forest") && !after.includes("%%{init"));
  assert.ok(after.endsWith("---\n" + PLAIN + "\n"));
});

test("--fix leaves unreadable settings and unclosed fences alone", async () => {
  const broken = fence('%%{init: {"theme": "base" "look": "neo"}}%%\n' + PLAIN);
  const unclosed = fence(PLAIN).slice(0, -4);
  const root = folder({ "a.md": broken, "b.md": unclosed });
  const { code, results } = await check(root, "--fix", ".");
  assert.equal(code, 1);
  assert.ok(results.every((r) => r.reason && !r.fixed));
  assert.equal(read(root, "a.md"), broken);
  assert.equal(read(root, "b.md"), unclosed);
});

test("a renderer changes what matches", async () => {
  const root = folder({ "a.mmd": themed(PLAIN, "ocean-depth", { renderer: "github" }) });
  assert.equal((await check(root, "--renderer", "github", ".")).code, 0);
  const plain = folder({ "a.mmd": PLAIN });
  assert.equal((await check(plain, "--renderer", "github", "--fix", ".")).code, 0);
  assert.match(read(plain, "a.mmd"), /look: classic/);
});

test("takes the version that a Confluence app runs", async () => {
  const pie = '%%{init: {"pie": {"legendPosition": "center"}}}%%\npie\n  "Dogs": 3\n  "Cats": 1';
  const version = ["--renderer", "confluence", "--mermaid-version", "12.1.0"];
  const root = folder({ "a.mmd": pie });
  assert.equal((await check(root, ...version, "--fix", ".")).code, 0);
  assert.equal((await check(root, ...version, ".")).code, 0);
  assert.equal((await check(root, "--renderer", "confluence", ".")).code, 1);

  const apply = join(dirname(script), "apply-theme.mjs");
  const plain = folder({ "a.mmd": pie });
  const args = ["ocean-depth", "a.mmd", "confluence", "12.1.0"];
  assert.equal((await runCli(apply, args, plain)).stdout.trim(), read(root, "a.mmd").trim());
});

test("takes a complete theme file and the older palette file", async () => {
  const colors = builtinTheme("ocean-depth").colors.map((c) =>
    c.key === "primaryColor" ? { ...c, value: "#123456" } : c
  );
  const complete = profileToPortableJson(
    createGovernanceProfile({ id: "team", name: "Team", colors, look: "neo" })
  );
  const palette = JSON.stringify({ type: "mtb-palette", id: "old", name: "Old", colors });
  for (const [content, look] of [
    [complete, "neo"],
    [palette, "classic"],
  ]) {
    const root = folder({ "team.theme.json": content, "d/a.mmd": PLAIN });
    const fixed = await run(root, "--theme", "team.theme.json", "--fix", "d");
    assert.equal(fixed.status, 0, fixed.stderr + fixed.stdout);
    assert.match(
      read(root, "d/a.mmd"),
      new RegExp('"look": "' + look + '".*"primaryColor": "#123456"')
    );
  }
});

test(
  "never follows a symlink out of the folder",
  { skip: process.platform === "win32" },
  async () => {
    const outside = folder({ "secret.md": fence(PLAIN) });
    const root = folder({ "a.mmd": themed() });
    symlinkSync(outside, join(root, "dir"));
    symlinkSync(join(outside, "secret.md"), join(root, "file.md"));
    const { code, results, skipped } = await check(root, "--fix", ".");
    assert.equal(code, 0);
    assert.equal(results.length, 1);
    assert.equal(skipped.length, 2);
    assert.equal(read(outside, "secret.md"), fence(PLAIN));

    const named = await check(root, "--fix", "file.md");
    assert.equal(named.code, 1);
    assert.equal(read(outside, "secret.md"), fence(PLAIN));
  }
);

test("bad usage and unreadable theme files exit 2", async () => {
  const root = folder({
    "a.mmd": PLAIN,
    "bad.json": "{",
    "bundle.json": JSON.stringify({ type: "mtb-theme-library", schemaVersion: 1, themes: [] }),
    "color.json": JSON.stringify({
      type: "mtb-palette",
      colors: [{ key: "primaryColor", label: "p", value: "#zz" }],
    }),
    "x.txt": "",
  });
  for (const args of [
    [],
    ["a.mmd"],
    ["--theme", "ocean-depth"],
    ["--theme", "nope", "a.mmd"],
    ["--theme", "bad.json", "a.mmd"],
    ["--theme", "bundle.json", "a.mmd"],
    ["--theme", "color.json", "a.mmd"],
    ["--theme", "ocean-depth", "missing"],
    ["--theme", "ocean-depth", "x.txt"],
    ["--theme", "ocean-depth", "--renderer", "nope", "a.mmd"],
    ["--theme", "ocean-depth", "--wat", "a.mmd"],
    ["--theme", "ocean-depth", "--renderer", "confluence", "--mermaid-version", "12", "a.mmd"],
    ["--theme", "ocean-depth", "--renderer", "github", "--mermaid-version", "12.1.0", "a.mmd"],
    ["--theme", "ocean-depth", "--mermaid-version", "12.1.0", "a.mmd"],
  ]) {
    const result = await run(root, ...args);
    assert.equal(result.status, 2, args.join(" ") + ": " + result.stdout);
    assert.ok(result.stderr.trim());
  }
});

test("warns about a line that Loop refuses, and only for Loop", async () => {
  const code = "flowchart TD\n  A[" + "x".repeat(240) + "]";
  const loop = { renderer: "m365-loop" };
  const root = folder({ "a.mmd": themed(code, "ocean-depth", loop), "b.mmd": code });
  const args = ["--theme", "ocean-depth", "--renderer", "m365-loop", "a.mmd"];
  const { status, stdout } = await run(root, ...args);
  assert.equal(status, 0);
  assert.match(stdout, /Warning: Loop refuses a diagram with any line over 200 characters/);

  const fixed = await check(root, "--renderer", "m365-loop", "--fix", "b.mmd");
  assert.equal(fixed.results[0].fixed, true);
  assert.match(fixed.results[0].warning, /has 245/);
  assert.equal((await check(root, "b.mmd")).results[0].warning, undefined);

  const apply = join(dirname(script), "apply-theme.mjs");
  const applied = await runCli(apply, ["ocean-depth", "b.mmd", "m365-loop"], root);
  assert.match(applied.stderr, /Loop refuses/);
  assert.ok(applied.stdout.includes("x".repeat(240)));
});
