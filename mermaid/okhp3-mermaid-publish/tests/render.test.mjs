// Draws real diagrams with the pinned packages. The first run downloads them from npm.
//   node --test tests/render.test.mjs
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, test } from "node:test";
import { fileURLToPath } from "node:url";

const pipeline = fileURLToPath(new URL("../references/render-pipeline.sh", import.meta.url));
const folder = mkdtempSync(join(tmpdir(), "render-"));
after(() => rmSync(folder, { recursive: true }));

function draw(name, source, ...flags) {
  const output = join(folder, name);
  const input = `${output}.mmd`;
  writeFileSync(input, source);
  const run = spawnSync("bash", [pipeline, input, output, ...flags], { encoding: "utf8" });
  assert.equal(readFileSync(input, "utf8"), source, "the source changed");
  return { status: run.status, log: run.stdout + run.stderr, file: existsSync(output) ? readFileSync(output) : null };
}
const pngSize = (file) => {
  assert.equal(file.subarray(1, 4).toString(), "PNG");
  return [file.readUInt32BE(16), file.readUInt32BE(20)];
};

const FLOW = "flowchart LR\n  A[Request] --> B{Approved?}\n";
const PROCESS = 'process-map LR\nstart s1 "Request received"\ntask:user t1 "Review request"\nend e1 "Done"\ns1 --> t1 --> e1\n';

test("an SVG has plain colors unless live ones are asked for", () => {
  const plain = draw("plain.svg", FLOW);
  assert.equal(plain.status, 0, plain.log);
  assert.doesNotMatch(plain.file.toString(), /var\(--/);
  assert.match(plain.file.toString(), /Request/);
  const live = draw("live.svg", FLOW, "--live-colors");
  assert.equal(live.status, 0, live.log);
  assert.match(live.file.toString(), /var\(--/);
});

test("a PNG is twice the size of the drawing", () => {
  const svg = draw("size.svg", FLOW).file.toString();
  const [width] = /viewBox="[^"]*?([\d.]+)[ ,]+([\d.]+)"/.exec(svg).slice(1).map(Number);
  const png = draw("size.png", FLOW);
  assert.equal(png.status, 0, png.log);
  assert.ok(Math.abs(pngSize(png.file)[0] - 2 * width) <= 2);
});

test("a process map becomes a PNG", () => {
  const { status, log, file } = draw("process.png", PROCESS);
  assert.equal(status, 0, log);
  assert.ok(pngSize(file)[0] > 300);
});

test("ELK, hand-drawn and math are drawn, not skipped with a warning", () => {
  const { status, log } = draw("extras.svg", `---\nconfig:\n  layout: elk\n  look: handDrawn\n---\nflowchart LR\n  A["$$x^2$$"] --> B\n`);
  assert.equal(status, 0, log);
  assert.doesNotMatch(log, /Warning/);
});

test("a PNG warns about what it leaves out", () => {
  const linked = draw("linked.png", 'flowchart LR\n  A --> B@{ img: "https://example.com/logo.png", label: "Logo", w: 60, h: 60 }\n');
  assert.equal(linked.status, 0, linked.log);
  assert.match(linked.log, /Warning: .*example\.com\/logo\.png/);
  const file = draw("file.png", 'flowchart LR\n  A --> B@{ img: "logo.png", label: "Logo", w: 60, h: 60 }\n');
  assert.match(file.log, /Warning: .*pictures: logo\.png/);
  const long = draw("long.png", `flowchart LR\n  ${Array.from({ length: 120 }, (_, i) => `n${i}[Step number ${i}]`).join(" --> ")}\n`);
  assert.equal(long.status, 0, long.log);
  assert.match(long.log, /Warning: .*too long/);
});

test("text output shows the labels", () => {
  const { status, log, file } = draw("flow.txt", FLOW);
  assert.equal(status, 0, log);
  assert.match(file.toString(), /Request/);
});

test("a syntax error gives its line and keeps the earlier picture", () => {
  const first = draw("keep.svg", FLOW).file;
  const second = draw("keep.svg", "flowchart LR\n  A -->\n");
  assert.equal(second.status, 3);
  assert.match(second.log, /line 2/);
  assert.deepEqual(second.file, first);
});
