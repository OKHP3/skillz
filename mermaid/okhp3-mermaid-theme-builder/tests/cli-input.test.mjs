/** What the scripts do with input that is wrong, or wrapped in something else. */

import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { applyTheme } from "../scripts/apply-theme.mjs";
import { generatePromptScaffold } from "../scripts/generate-prompt-scaffold.mjs";
import { dedent, findDiagrams, splitLines } from "../scripts/lib/markdown.mjs";
import { profileToPortableJson } from "../scripts/lib/theme-core.mjs";
import { builtinTheme } from "../scripts/lib/theme.mjs";
import { normalizeMermaid } from "../scripts/normalize-mermaid.mjs";
import { validateTheme } from "../scripts/validate-theme.mjs";
import { runCli } from "./run-cli.mjs";

const folder = mkdtempSync(join(tmpdir(), "theme-skill-"));
process.on("exit", () => rmSync(folder, { recursive: true, force: true }));

function file(name, text) {
  const path = join(folder, name);
  writeFileSync(path, text);
  return path;
}

const run = (name, ...argv) =>
  runCli(fileURLToPath(new URL("../scripts/" + name + ".mjs", import.meta.url)), argv);

const flow = file("flow.mmd", "flowchart TD\n  A --> B\n");
const themeFile = (name, change) =>
  file(name, profileToPortableJson({ ...builtinTheme("overkill-hill"), ...change }));

test("wrong input gives one line and exit code 2", async () => {
  const cases = [
    ["apply-theme", ["ocean-depth", flow, "loop"], /Unknown renderer "loop".*m365-loop/],
    ["apply-theme", ["no-such-theme", flow], /not a palette id or a readable file/],
    ["apply-theme", ["ocean-depth", join(folder, "none.mmd")], /Cannot read the file/],
    ["apply-theme", ["ocean-depth", file("empty.mmd", "\n")], /The file is empty/],
    [
      "apply-theme",
      ["ocean-depth", file("page.md", "# T\n\n```mermaid\npie\n```\n")],
      /The file is Markdown/,
    ],
    ["generate-prompt-scaffold", ["askjamie", "notionn"], /Unknown renderer/],
    ["generate-prompt-scaffold", ["askjamie", "notion", "Z"], /Unknown format "Z"/],
    ["normalize-mermaid", [join(folder, "none.md")], /Cannot read the file/],
    ["validate-theme", [join(folder, "none.mmd")], /Cannot read the file/],
    ["detect-diagram", [join(folder, "none.mmd")], /Cannot read the file/],
  ];
  for (const [script, argv, message] of cases) {
    const { status, stdout, stderr } = await run(script, ...argv);
    assert.equal(status, 2, script + " " + argv.join(" "));
    assert.equal(stdout, "");
    assert.match(stderr, message);
    assert.equal(stderr.trim().split("\n").length, 1);
  }
});

test("both functions refuse a renderer that does not exist", () => {
  assert.throws(() => applyTheme("pie", "askjamie", { renderer: "loop" }), /Unknown renderer/);
  assert.throws(() => generatePromptScaffold("askjamie", { targetRenderer: "x" }), /Unknown/);
});

test("text that is no diagram gets a warning", async () => {
  const { status, stderr } = await run("apply-theme", "askjamie", file("prose.mmd", "Dear all,\n"));
  assert.equal(status, 0);
  assert.match(stderr, /no known diagram type/);
});

test("a theme file works in every script, with or without a byte order mark", async () => {
  const path = themeFile("team.theme.json", {});
  const marked = file("marked.theme.json", "\uFEFF" + readFileSync(path, "utf8"));
  for (const theme of [path, marked]) {
    assert.equal((await run("apply-theme", theme, flow)).status, 0);
    assert.equal((await run("generate-prompt-scaffold", theme, "github", "b")).status, 0);
  }
});

test("a theme file with a color that is none is refused", async () => {
  const good = readFileSync(themeFile("good.json", {}), "utf8");
  const { value } = builtinTheme("overkill-hill").colors.find(({ key }) => key === "primaryColor");
  const bad = file("bad.json", good.replaceAll(value, "notacolor;}"));
  const { status, stderr } = await run("apply-theme", bad, flow);
  assert.equal(status, 2);
  assert.match(stderr, /primaryColor/);
});

test("a theme file may hold any CSS color, and keys that are no color", async () => {
  const css = {
    primaryColor: "hsl(-120, 50%, 50%)",
    secondaryColor: "color(srgb 0.5 0.2 0.1)",
    nodeBorder: "oklch(0.5 0.1 200)",
  };
  const colors = builtinTheme("overkill-hill").colors.map((color) =>
    css[color.key] ? { ...color, value: css[color.key] } : color
  );
  colors.push({ key: "pieOpacity", label: "Opacity", value: "0.7" });
  const { status, stderr } = await run("apply-theme", themeFile("css.json", { colors }), flow);
  assert.equal(status, 0, stderr);
});

test("a theme file without a color that is needed is refused", async () => {
  const colors = builtinTheme("overkill-hill").colors.filter(({ key }) => key !== "nodeBorder");
  const { status, stderr } = await run("apply-theme", themeFile("part.json", { colors }), flow);
  assert.equal(status, 2);
  assert.match(stderr, /missing required variable "nodeBorder"/);
});

test("the renderer that a theme file records gets its warnings too", async () => {
  const theme = themeFile("loop.theme.json", { rendererTarget: "m365-loop" });
  const wide = file("wide.mmd", 'flowchart TD\n  A["' + "word ".repeat(50) + '"]\n');
  assert.match((await run("apply-theme", theme, wide)).stderr, /over 200 characters/);
  assert.match((await run("check-drift", "--theme", theme, wide)).stdout, /over 200 characters/);
});

test("normalize finds the diagram among other code blocks", () => {
  const diagram = "graph TD\n  A-->B";
  const bash = "```bash\nnpm i\n```\n";
  for (const text of [
    bash + "Then this:\n```\n" + diagram + "\n```\n",
    bash + "\n```\n" + diagram + "\n```\nDone.",
    "```mmd\n" + diagram + "\n```\nDone.",
    "```text\n" + diagram + "\n```\nDone.",
    "````\n" + diagram + "\n````\nDone.",
    bash + "\n" + diagram,
  ]) {
    assert.equal(normalizeMermaid(text), diagram, text);
  }
});

test("normalize returns a whole block, and the right one", () => {
  const wrap = (code, label = "") => "```" + label + "\n" + code + "\n```\n";
  const around = (code) => "Here you go:\n\n" + wrap(code) + "\nLet me know!\n";
  for (const code of [
    "graph TD; A-->B\n%% second part\nB-->C",
    "---\nid: x\ntitle: T\n---\ngraph TD\n  A-->B",
    "---\n# note\nconfig:\n  look: neo\n---\ngraph TD\n  A-->B",
  ]) {
    assert.equal(normalizeMermaid(around(code)), code);
  }
  const diagram = "flowchart TD\n  A-->B";
  for (const other of [
    wrap("%%time\nx = 1", "python"),
    wrap("---\ntitle: Foo", "yaml"),
    "---\ntitle: Docs page\n---\n\n",
  ]) {
    assert.equal(normalizeMermaid(other + "\nThen:\n\n" + wrap(diagram)), diagram, other);
  }
  const indented = "Text\n\n    ```\n    flowchart TD\n      A-->B\n    ```\n\nBye";
  assert.equal(normalizeMermaid(indented), diagram);
});

test("normalize knows every way a diagram can begin", () => {
  for (const code of [
    'pie title Pets\n  %% estimate\n  "Dogs": 3',
    "graph TD; A-->B\n%% second\nB-->C",
    "classDiagram-v2\n  class A",
    "---\n# note\nconfig:\n  look: neo\n---\ngraph TD\n  A-->B",
  ]) {
    assert.equal(normalizeMermaid(code), code);
    if (!code.startsWith("---")) assert.equal(normalizeMermaid("Here:\n\n" + code), code);
    assert.equal(normalizeMermaid("Here:\n\n```text\n" + code + "\n```\nBye"), code);
    const page = "Here:\n\n````markdown\n# T\n\n```mermaid\n" + code + "\n```\n````\nBye";
    assert.equal(normalizeMermaid(page), code);
  }
});

test("--fix keeps indented settings behind a quote marker without a space", async () => {
  const quoted =
    ">```mermaid\n>---\n>title: |\n>  Order flow\n>---\n>flowchart TD\n>  A --> B\n>```\n";
  const path = file("quoted.md", quoted);
  const { status, stdout } = await run("check-drift", "--theme", "ocean-depth", "--fix", path);
  assert.equal(status, 0, stdout);
  assert.match(readFileSync(path, "utf8"), /^>title: \|\n> {2}Order flow$/m);
});

test("a quoted diagram keeps the indentation of its settings", () => {
  const lines = splitLines("> ```mermaid\n> config:\n>  flowchart:\n> ```");
  const [{ lead }] = findDiagrams(lines);
  assert.equal(dedent(lines[2].text, lead), " flowchart:");
});

test("fences are found inside nested lists and quotes", () => {
  const nested = "- > ```mermaid\n  > pie\n  > ```\n\nNext\n\n```mermaid\npie\n```\n";
  assert.deepEqual(
    findDiagrams(splitLines(nested)).map(({ line }) => line),
    [1, 7]
  );
  assert.equal(findDiagrams(splitLines("- - ```mermaid\n    pie\n    ```\n")).length, 1);
});

test("an indented fence counts in MDX and in MkDocs containers, not in plain Markdown", () => {
  const block = "\n    ```mermaid\n    pie\n    ```\n";
  const count = (text, options) => findDiagrams(splitLines(text), options).length;
  assert.equal(count("Text" + block), 0);
  assert.equal(count("Text" + block, { mdx: true }), 1);
  for (const holder of [
    '!!! note "Read"',
    "!!!note",
    '??? "Title"',
    "??? tip",
    "???+ tip",
    '=== "Tab"',
  ]) {
    assert.equal(count(holder + block), 1, holder);
  }
});

test("validate accepts Windows line endings and the Neo look", () => {
  const code = applyTheme("---\ntitle: x\n---\ngraph TD\n  A-->B", "askjamie", {
    renderer: "obsidian",
  });
  assert.equal(validateTheme(code.replace(/\n/g, "\r\n")).valid, true);
  const neo = { ...builtinTheme("overkill-hill"), look: "neo" };
  for (const source of ["flowchart TD\n  A --> B", "gitGraph\n  commit"]) {
    assert.deepEqual(validateTheme(applyTheme(source, neo, { renderer: "mermaid-live" })), {
      valid: true,
      errors: [],
      warnings: [],
    });
  }
});
