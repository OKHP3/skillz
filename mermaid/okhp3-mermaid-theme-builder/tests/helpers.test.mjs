import { test } from "node:test";
import assert from "node:assert/strict";
import { generatePromptScaffold } from "../scripts/generate-prompt-scaffold.mjs";
import { normalizeMermaid } from "../scripts/normalize-mermaid.mjs";

test("normalize strips fences and prose and keeps front matter", () => {
  const diagram = "---\ntitle: T\n---\nflowchart TD\n  A --> B";
  assert.equal(normalizeMermaid(diagram), diagram);
  assert.equal(normalizeMermaid("Here it is:\n\n" + diagram), diagram);
  assert.equal(normalizeMermaid("Look:\n~~~mermaid\n" + diagram + "\n~~~\nDone."), diagram);
  assert.equal(normalizeMermaid('```\npie\n  "a": 1\n```'), 'pie\n  "a": 1');
  assert.equal(
    normalizeMermaid("Info: your diagram\n\ngraph LR\n  A --> B"),
    "graph LR\n  A --> B"
  );
});

test("each scaffold format carries the directive for the palette", () => {
  for (const format of ["A", "B", "C"]) {
    const result = generatePromptScaffold("ocean-depth", { format, targetRenderer: "github" });
    assert.match(result, /%%\{init: .*"primaryColor": "#1a4f8a"/);
    assert.match(result, /GitHub/);
  }
});
