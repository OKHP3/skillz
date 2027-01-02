/**
 * check-drift.mjs
 * Enforce one theme across the Mermaid diagrams of a repository.
 *
 * node check-drift.mjs --theme <file or palette id> [--renderer <id> [--mermaid-version <x.y.z>]] [--fix] [--json] <paths>
 *
 * Exit codes: 0 clean, 1 drift, 2 bad usage or unreadable input.
 */

import {
  lstatSync,
  readdirSync,
  readFileSync,
  realpathSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { extname, join, relative, sep } from "node:path";
import { isMain, printable, UsageError } from "./lib/cli.mjs";
import { dedent, findDiagrams, splitLines } from "./lib/markdown.mjs";
import {
  describeLongLine,
  detectDiagram,
  findLongLine,
  RENDERER_PROFILES,
} from "./lib/theme-core.mjs";
import { hostProfile, loadTheme, readThemeSettings, themedCode } from "./lib/theme.mjs";

export { loadTheme };

const USAGE =
  "Usage: node check-drift.mjs --theme <theme.json or palette id> [--renderer <id> [--mermaid-version <x.y.z>]] [--fix] [--json] <files or folders>";
const DIAGRAM_FILES = new Set([".mmd", ".mermaid"]);
const MARKDOWN_FILES = new Set([".md", ".mdx"]);
const STATUS = {
  matches: "matches",
  "no-theme": "no theme",
  "different-theme": "different theme",
  "unreadable-settings": "unreadable settings",
};
const SHOWN_DIFFERENCES = 5;

/** Spelling differences that Mermaid would draw the same way. */
function comparable(path, value) {
  if (value === undefined) return undefined;
  if (path === "look" && value === "classic") return undefined;
  if ((path === "handDrawn" || path === "darkMode") && value === false) return undefined;
  const text = JSON.stringify(value);
  if (typeof value !== "string") return text;
  if (/fontFamily$/.test(path))
    return value
      .replace(/["']/g, "")
      .replace(/\s*,\s*/g, ",")
      .trim();
  const hex = value.match(/^#([0-9a-f]{3,8})$/i)?.[1].toLowerCase();
  if (!hex) return text;
  return hex.length === 3 || hex.length === 4 ? [...hex].map((c) => c + c).join("") : hex;
}

export function checkDiagram(code, theme, renderer, hostVersion) {
  const { family } = detectDiagram(code);
  const actual = readThemeSettings(code);
  if (actual.unreadable) return { family, status: "unreadable-settings", differences: [] };

  const expected = readThemeSettings(
    themedCode(code, theme, family, { renderer, hostVersion })
  ).values;
  const differences = [...new Set([...expected.keys(), ...actual.values.keys()])]
    .filter(
      (path) => comparable(path, expected.get(path)) !== comparable(path, actual.values.get(path))
    )
    .map((variable) => ({
      variable,
      expected: expected.get(variable) ?? null,
      actual: actual.values.get(variable) ?? null,
    }));
  const themed = [...actual.values.keys()].some((path) =>
    /(?:^|\.)theme(?:Variables\.|CSS$|$)/.test(path)
  );
  const status = differences.length === 0 ? "matches" : themed ? "different-theme" : "no-theme";
  return { family, status, differences };
}

/** Replace one diagram's lines. Lines the theme did not touch keep their exact bytes. */
function rewrite(lines, block, code, eol) {
  const old = lines.slice(block.start, block.end);
  let blank = 0;
  while (blank < old.length && !dedent(old[old.length - 1 - blank].text, block.lead).trim())
    blank++;
  const content = old.slice(0, old.length - blank);
  const next = code.split("\n");
  let same = 0;
  while (
    same < Math.min(next.length, content.length) &&
    next[next.length - 1 - same].trimEnd() ===
      dedent(content[content.length - 1 - same].text, block.lead).trimEnd()
  ) {
    same++;
  }
  // A quote marker takes the space after it, so indented text needs one more.
  const gap = (text) => (block.lead.endsWith(">") && /^[ \t]/.test(text) ? " " : "");
  const written = next.slice(0, next.length - same).map((text) => ({
    text: text ? block.lead + gap(text) + text : block.lead.trimEnd(),
    eol,
  }));
  if (same === 0) written[written.length - 1].eol = content[content.length - 1].eol;
  return [...written, ...content.slice(content.length - same), ...old.slice(old.length - blank)];
}

const lineName = ({ line }) => "Line " + line + " of this diagram";

function processFile(path, { theme, renderer, hostVersion, fix }) {
  const bytes = readFileSync(path);
  const decoded = bytes.toString("utf8");
  const bom = decoded.startsWith("\uFEFF") ? "\uFEFF" : "";
  let lines = splitLines(decoded.slice(bom.length));
  const whole = DIAGRAM_FILES.has(extname(path).toLowerCase());
  const blocks = whole
    ? [{ line: 1, start: 0, end: lines.length, lead: "", closed: true }]
    : findDiagrams(lines, { mdx: extname(path).toLowerCase() === ".mdx" });
  const eol = lines.find((line) => line.eol)?.eol ?? "\n";
  const host = hostProfile(theme, renderer, hostVersion);
  const results = [];
  let changed = false;

  // Bottom up, so that a rewrite does not move the blocks still to be read.
  for (const block of blocks.reverse()) {
    const codeOf = (slice) => slice.map((line) => dedent(line.text, block.lead)).join("\n");
    const code = codeOf(lines.slice(block.start, block.end));
    if (!code.trim()) continue;
    const result = { line: block.line, ...checkDiagram(code, theme, renderer, hostVersion) };
    results.unshift(result);
    const longLine = findLongLine(host, code);
    if (longLine) {
      result.warning = describeLongLine(host, longLine, lineName(longLine));
    }
    if (!fix || result.status === "matches") continue;

    let reason;
    if (result.status === "unreadable-settings") reason = "correct the settings by hand";
    else if (result.family === "unknown") reason = "unknown diagram family";
    else if (!block.closed) reason = "the fence is not closed";
    else if (!Buffer.from(decoded).equals(bytes)) reason = "the file is not valid UTF-8";
    if (!reason) {
      const themed = themedCode(code, theme, result.family, { renderer, hostVersion });
      const replacement = rewrite(lines, block, themed, eol);
      // Never write something that would still fail the check, or that is no longer that diagram.
      const verified = checkDiagram(codeOf(replacement), theme, renderer, hostVersion);
      if (verified.status === "matches" && verified.family === result.family) {
        lines = [...lines.slice(0, block.start), ...replacement, ...lines.slice(block.end)];
        result.fixed = true;
        const left = findLongLine(host, codeOf(replacement));
        if (left) {
          result.warning = describeLongLine(host, left, lineName(left));
        } else delete result.warning;
        changed = true;
      } else reason = "the themed result could not be verified";
    }
    if (reason) result.reason = reason;
  }

  if (changed) writeFileSync(path, bom + lines.map((line) => line.text + line.eol).join(""));
  return results;
}

const supported = (path) => {
  const extension = extname(path).toLowerCase();
  return DIAGRAM_FILES.has(extension) || MARKDOWN_FILES.has(extension);
};

const within = (root, path) => {
  const rest = relative(root, path);
  return rest !== ".." && !rest.startsWith(`..${sep}`) && rest !== path;
};

/** Files to check. Symlinks met on the way are never followed. */
function collect(paths) {
  const files = new Map();
  const skipped = [];
  const add = (path, readOnly) => {
    const real = realpathSync(path);
    if (!files.has(real)) files.set(real, { path, readOnly });
  };
  const walk = (root, folder) => {
    const entries = readdirSync(folder, { withFileTypes: true });
    for (const entry of entries.sort((a, b) => (a.name < b.name ? -1 : 1))) {
      const path = join(folder, entry.name);
      if (entry.isSymbolicLink()) {
        let target;
        try {
          target = realpathSync(path);
        } catch {
          continue;
        }
        if (!within(realpathSync(root), target)) {
          skipped.push({ path, reason: "symlink points outside the folder" });
        }
      } else if (entry.isDirectory()) {
        if (entry.name !== "node_modules" && !entry.name.startsWith(".")) walk(root, path);
      } else if (entry.isFile() && supported(path)) {
        add(path, false);
      }
    }
  };
  for (const path of paths) {
    let stats;
    try {
      stats = statSync(path);
    } catch {
      throw new UsageError("No such file or folder: " + path);
    }
    if (stats.isDirectory()) walk(path, path);
    else if (!supported(path)) throw new UsageError("Not a Mermaid or Markdown file: " + path);
    else add(path, lstatSync(path).isSymbolicLink());
  }
  return { files: [...files.values()], skipped };
}

export function checkDrift({ theme, renderer, hostVersion, fix = false, paths }) {
  const { files, skipped } = collect(paths);
  const results = [];
  for (const { path, readOnly } of files) {
    for (const result of processFile(path, {
      theme,
      renderer,
      hostVersion,
      fix: fix && !readOnly,
    })) {
      if (fix && readOnly && result.status !== "matches") {
        result.reason = "the path is a symlink";
      }
      results.push({ file: relative(process.cwd(), path) || path, ...result });
    }
  }
  const count = (status) => results.filter((r) => r.status === status && !r.fixed).length;
  const summary = {
    diagrams: results.length,
    files: files.length,
    matches: count("matches"),
    noTheme: count("no-theme"),
    differentTheme: count("different-theme"),
    unreadableSettings: count("unreadable-settings"),
    fixed: results.filter((r) => r.fixed).length,
  };
  return { results, skipped, summary };
}

const shown = (value) =>
  value === null ? "unset" : printable(typeof value === "string" ? value : JSON.stringify(value));

function report({ results, skipped, summary }) {
  for (const result of results) {
    const note = result.fixed
      ? "  (fixed)"
      : result.reason
        ? `  (not fixed: ${result.reason})`
        : "";
    console.log(
      `${printable(result.file)}:${result.line}  ${result.family}  ${STATUS[result.status]}${note}`
    );
    if (result.warning) console.log(`    Warning: ${printable(result.warning)}`);
    if (result.status !== "different-theme" || result.fixed) continue;
    for (const d of result.differences.slice(0, SHOWN_DIFFERENCES)) {
      console.log(
        `    ${printable(d.variable)}: expected ${shown(d.expected)}, actual ${shown(d.actual)}`
      );
    }
    const more = result.differences.length - SHOWN_DIFFERENCES;
    if (more > 0) console.log(`    and ${more} more`);
  }
  for (const { path, reason } of skipped) console.log(`Skipped ${printable(path)}: ${reason}`);
  const { diagrams, files, matches, noTheme, differentTheme, unreadableSettings, fixed } = summary;
  const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
  console.log(
    `${plural(diagrams, "diagram")} in ${plural(files, "file")}: ${matches} match, ${noTheme} no theme, ` +
      `${differentTheme} different theme, ${unreadableSettings} unreadable settings, ${fixed} fixed.`
  );
}

function parseArgs(argv) {
  const args = { paths: [], fix: false, json: false };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--fix") args.fix = true;
    else if (arg === "--json") args.json = true;
    else if (arg === "--theme" || arg === "--renderer") {
      if (argv[i + 1] === undefined) throw new UsageError(arg + " needs a value");
      args[arg.slice(2)] = argv[++i];
    } else if (arg === "--mermaid-version") {
      args.hostVersion = argv[++i] ?? "";
    } else if (arg === "--") args.paths.push(...argv.splice(i + 1));
    else if (arg.startsWith("-")) throw new UsageError("Unknown option: " + arg);
    else args.paths.push(arg);
  }
  if (!args.theme) throw new UsageError("--theme is required");
  if (args.paths.length === 0) throw new UsageError("Name at least one file or folder");
  const ids = RENDERER_PROFILES.map((profile) => profile.id);
  if (args.renderer !== undefined && !ids.includes(args.renderer)) {
    throw new UsageError('Unknown renderer "' + args.renderer + '". Use one of: ' + ids.join(", "));
  }
  return args;
}

export function main(argv) {
  try {
    const args = parseArgs([...argv]);
    const theme = loadTheme(args.theme);
    const host = hostProfile(theme, args.renderer, args.hostVersion);
    const outcome = checkDrift({ ...args, theme });
    if (args.json) {
      const header = {
        theme: { id: theme.id, name: theme.name },
        renderer: host?.id ?? null,
      };
      console.log(JSON.stringify({ ...header, ...outcome }, null, 2));
    } else report(outcome);
    const { noTheme, differentTheme, unreadableSettings } = outcome.summary;
    return noTheme + differentTheme + unreadableSettings > 0 ? 1 : 0;
  } catch (error) {
    console.error(printable(error.message));
    if (error instanceof UsageError) console.error(USAGE);
    return 2;
  }
}

if (isMain(import.meta.url)) process.exitCode = main(process.argv.slice(2));
