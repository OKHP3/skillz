import { spawnSync } from "node:child_process";
import { resolve } from "node:path";

const SKIPPED_DIRECTORIES = new Set([".git", "node_modules", "__pycache__"]);
// A plugin icon stays in the repository that owns the skill, because the security
// scan reports a package with a picture as incomplete. Copies are compared without it.
export const UNCOMPARED_FILE = ".claude-plugin/icon.png";
const REGULAR_BLOB_MODES = new Set(["100644", "100755"]);
const MAX_BUFFER = 512 * 1024 * 1024;

function git(checkout, args, input) {
  const result = spawnSync("git", args, {
    cwd: checkout,
    input,
    encoding: null,
    maxBuffer: MAX_BUFFER,
    windowsHide: true,
  });
  if (result.error) throw new Error(`Git ${args[0]} failed: ${result.error.message}`);
  if (result.status !== 0) {
    const detail = result.stderr?.toString("utf8").trim();
    throw new Error(`Git ${args[0]} failed${detail ? `: ${detail}` : ""}`);
  }
  return result.stdout;
}

function normalizeSurfaceRoot(surface) {
  if (!surface || typeof surface.id !== "string" || surface.id.length === 0) {
    throw new TypeError("Each surface must have a non-empty string id");
  }
  if (surface.discover === "family-directories") return null;
  if (typeof surface.root !== "string") throw new TypeError(`Surface ${surface.id} must have a string root`);
  const root = surface.root.replace(/\\/g, "/").replace(/^(?:\.\/)+/, "").replace(/\/+$/, "");
  if (root === "" || root === ".") return "";
  if (root.startsWith("/") || /^[A-Za-z]:/.test(root) || root.split("/").some((part) => part === ".." || part === "." || part === "")) {
    throw new TypeError(`Surface ${surface.id} has an unsafe root`);
  }
  return root;
}

// Read the tree once, then group each path under its first package. A nested
// SKILL.md is part of the enclosing package, just as it is on the filesystem.
function packagesInTree(tree, surfaces) {
  const entries = new TextDecoder("utf-8", { fatal: true }).decode(tree).split("\0").filter(Boolean).map((row) => {
    const tab = row.indexOf("\t");
    const [mode, , oid] = row.slice(0, tab).split(" ");
    return { mode, oid, path: row.slice(tab + 1) };
  });
  const markers = new Set(entries.filter(({ mode }) => REGULAR_BLOB_MODES.has(mode)).map(({ path }) => path));
  const packages = [];
  for (const surface of surfaces) {
    const byPath = new Map();
    const root = normalizeSurfaceRoot(surface);
    for (const { path, mode, oid } of entries) {
      const segments = path.split("/");
      if (segments.some((part) => SKIPPED_DIRECTORIES.has(part))) continue;
      // A null root means that the top-level directory must declare a family.
      if (root === null && !markers.has(`${segments[0]}/FAMILY.md`)) continue;
      let prefix = root === null ? `${segments[0]}/` : root ? `${root}/` : "";
      if (!path.startsWith(prefix)) continue;
      while (!markers.has(`${prefix}SKILL.md`)) {
        const slash = path.indexOf("/", prefix.length);
        if (slash === -1) break;
        prefix = path.slice(0, slash + 1);
      }
      if (!markers.has(`${prefix}SKILL.md`)) continue;
      if (mode === "160000") throw new Error(`Skill package contains a Git submodule: ${path}`);
      if (path.slice(prefix.length) === UNCOMPARED_FILE) continue;
      if (!byPath.has(prefix)) byPath.set(prefix, { surface: surface.id, path: prefix.slice(0, -1), files: [] });
      byPath.get(prefix).files.push({ path: path.slice(prefix.length), oid, mode });
    }
    packages.push(...byPath.values());
  }
  const byPath = (a, b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0;
  for (const pkg of packages) pkg.files.sort(byPath);
  return packages.sort(byPath);
}

function readBatch(checkout, packages) {
  const unique = new Set(packages.flatMap(({ files }) => files.map(({ oid }) => oid)));
  if (!unique.size) return new Map();
  const input = Buffer.from([...unique].join("\n") + "\n", "ascii");
  const output = git(checkout, ["cat-file", "--batch"], input);
  const contents = new Map();
  let offset = 0;
  for (const requested of unique) {
    const headerEnd = output.indexOf(10, offset);
    if (headerEnd === -1) throw new Error("Git returned an incomplete cat-file header");
    const header = output.subarray(offset, headerEnd).toString("ascii").split(" ");
    if (header.length !== 3 || header[0].toLowerCase() !== requested.toLowerCase() || header[1] !== "blob") {
      throw new Error(`Git did not return requested blob ${requested}`);
    }
    const size = Number(header[2]);
    if (!Number.isSafeInteger(size) || size < 0) throw new Error(`Git returned an invalid blob size for ${requested}`);
    const bodyStart = headerEnd + 1;
    const bodyEnd = bodyStart + size;
    if (bodyEnd >= output.length || output[bodyEnd] !== 10) throw new Error(`Git returned an incomplete blob ${requested}`);
    contents.set(requested, output.subarray(bodyStart, bodyEnd));
    offset = bodyEnd + 1;
  }
  return contents;
}

/** Read skill package files from a committed Git tree without reading the worktree. */
export function readCommittedSurfaces(checkout, surfaces, revision = "HEAD") {
  if (!Array.isArray(surfaces)) throw new TypeError("surfaces must be an array");
  if (typeof revision !== "string" || revision.length === 0 || /[\0\r\n]/.test(revision) || revision.startsWith("-")) {
    throw new TypeError("revision must be a non-empty Git revision");
  }
  const repository = resolve(checkout);
  const commit = git(repository, ["rev-parse", "--verify", "--quiet", "--end-of-options", `${revision}^{commit}`]).toString("ascii").trim();
  if (!/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/i.test(commit)) throw new Error("Git did not resolve revision to a full commit ID");

  const tree = git(repository, ["ls-tree", "-r", "-z", "--full-tree", commit]);
  const packages = packagesInTree(tree, surfaces);
  const contents = readBatch(repository, packages);
  return {
    commit,
    packages: packages.map((pkg) => ({
      surface: pkg.surface,
      path: pkg.path,
      files: pkg.files.map((file) => ({ path: file.path, bytes: contents.get(file.oid), mode: file.mode })),
    })),
  };
}
