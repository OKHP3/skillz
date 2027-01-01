#!/usr/bin/env node
// Compare every copy of a skill package against its declared owner.
//
// A skill can live on several surfaces: a distribution family in this
// registry, a project-local support tree, a publication mirror, or the same
// trees in a sibling repository. This check finds each copy, resolves one
// owner per skill from the ledger and the package's declared origin, and
// reports how each copy differs from that owner.
//
// It never writes to a skill package. With --write-baseline it rewrites the
// baseline file only. Node built-ins only.

import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { readCommittedSurfaces, UNCOMPARED_FILE } from "./committed-skill-files.mjs";

const SKIPPED_DIRECTORIES = new Set([".git", "node_modules", "__pycache__"]);
const DIFFERENCE_CLASSES = ["identical", "eol-only", "frontmatter-only", "divergent"];

export function normalizeRepository(value) {
  return String(value ?? "").trim().toLowerCase();
}

/** Read `name` and `metadata.origin` from SKILL.md frontmatter without a YAML dependency. */
export function readFrontmatter(text) {
  const normalized = text.replace(/\r\n/g, "\n");
  if (!normalized.startsWith("---\n")) return { name: "", origin: "", body: normalized, raw: "" };
  const end = normalized.indexOf("\n---", 4);
  if (end === -1) return { name: "", origin: "", body: normalized, raw: "" };
  const raw = normalized.slice(4, end);
  const afterFence = normalized.indexOf("\n", end + 1);
  const body = afterFence === -1 ? "" : normalized.slice(afterFence + 1);
  const scalar = (pattern) => {
    const match = raw.match(pattern);
    if (!match) return "";
    return match[1].trim().replace(/^["']|["']$/g, "").trim();
  };
  return {
    name: scalar(/^name:[ \t]*(.+)$/m),
    origin: scalar(/^[ \t]+origin:[ \t]*(.+)$/m),
    body,
    raw,
  };
}

function listFiles(root) {
  const files = [];
  const walk = (directory) => {
    for (const entry of readdirSync(directory, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) {
      if (entry.isDirectory()) {
        if (!SKIPPED_DIRECTORIES.has(entry.name)) walk(join(directory, entry.name));
      } else if (entry.isFile()) {
        files.push(relative(root, join(directory, entry.name)).split(sep).join("/"));
      }
    }
  };
  walk(root);
  return files.filter((path) => path !== UNCOMPARED_FILE);
}

function sha256(buffer) {
  return createHash("sha256").update(buffer).digest("hex");
}

function stripCarriageReturns(buffer) {
  return Buffer.from(buffer.toString("latin1").replace(/\r\n/g, "\n"), "latin1");
}

/** Inventory a working directory, including untracked files. */
export function readPackage(directory) {
  const entries = listFiles(directory).sort().map((path) => ({ path, bytes: readFileSync(join(directory, path)) }));
  return summarizePackage(directory, entries);
}

/** Both input sources use the same classification and content hashes. */
function summarizePackage(directory, entries) {
  const files = new Map();
  const exact = createHash("sha256");
  let skillText = "";
  for (const { path, bytes, mode } of entries) {
    const digest = sha256(bytes);
    const eol = bytes.includes(0) || !bytes.includes(13) ? digest : sha256(stripCarriageReturns(bytes));
    files.set(path, { exact: digest, eol, mode });
    exact.update(path).update("\0").update(mode ?? "").update("\0").update(digest);
    if (path === "SKILL.md") skillText = bytes.toString("utf8");
  }
  const frontmatter = readFrontmatter(skillText);
  return {
    directory,
    digest: exact.digest("hex"),
    files,
    name: frontmatter.name,
    origin: frontmatter.origin,
    bodyDigest: sha256(Buffer.from(frontmatter.body, "utf8")),
  };
}

/** Classify how a copy differs from its owner, from least to most significant. */
export function classifyDifference(owner, copy) {
  const paths = new Set([...owner.files.keys(), ...copy.files.keys()]);
  const onlyInOwner = [];
  const onlyInCopy = [];
  const changed = [];
  let eolOnly = true;
  for (const path of [...paths].sort()) {
    const a = owner.files.get(path);
    const b = copy.files.get(path);
    if (!a) onlyInCopy.push(path);
    else if (!b) onlyInOwner.push(path);
    else if (a.exact !== b.exact || a.mode !== b.mode) {
      changed.push(path);
      if (a.eol !== b.eol || a.mode !== b.mode) eolOnly = false;
    }
  }
  const sameFileSet = onlyInOwner.length === 0 && onlyInCopy.length === 0;
  let difference = "divergent";
  if (sameFileSet && changed.length === 0) difference = "identical";
  else if (sameFileSet && eolOnly) difference = "eol-only";
  else if (sameFileSet && changed.length === 1 && changed[0] === "SKILL.md" &&
    owner.files.get("SKILL.md").mode === copy.files.get("SKILL.md").mode && owner.bodyDigest === copy.bodyDigest) {
    difference = "frontmatter-only";
  }
  return { difference, changed, onlyInOwner, onlyInCopy };
}

function isDirectory(path) {
  return existsSync(path) && statSync(path).isDirectory();
}

/** Find skill packages under a surface root. A package is a directory holding SKILL.md. */
function findPackages(root) {
  const found = [];
  if (!isDirectory(root)) return found;
  const walk = (directory) => {
    if (existsSync(join(directory, "SKILL.md"))) {
      found.push(directory);
      return;
    }
    for (const entry of readdirSync(directory, { withFileTypes: true })) {
      if (entry.isDirectory() && !SKIPPED_DIRECTORIES.has(entry.name)) walk(join(directory, entry.name));
    }
  };
  walk(root);
  return found.sort();
}

function surfaceRoots(checkout, surface) {
  if (surface.discover === "family-directories") {
    return readdirSync(checkout, { withFileTypes: true })
      .filter((entry) => entry.isDirectory() && existsSync(join(checkout, entry.name, "FAMILY.md")))
      .map((entry) => join(checkout, entry.name))
      .sort();
  }
  return [join(checkout, surface.root)];
}

function* workingPackages(checkout, surfaces) {
  for (const surface of surfaces) {
    for (const root of surfaceRoots(checkout, surface)) {
      for (const directory of findPackages(root)) {
        yield { surface: surface.id, path: relative(checkout, directory).split(sep).join("/"), pkg: readPackage(directory) };
      }
    }
  }
}

/**
 * Build the inventory, resolve one owner per skill, and compare every other copy to it.
 * `checkouts` maps a repository name to a local directory. Repositories without a
 * checkout are skipped and listed in the result.
 */
export function inspectSurfaces(ledger, checkouts, { committed = false, commits = {} } = {}) {
  const registry = normalizeRepository(ledger.registry);
  const inspectedCommits = {};
  const copies = [];
  const misnamed = [];
  const skippedRepositories = [];
  const ownerSurfaceByRepository = new Map();

  for (const [repositoryName, repository] of Object.entries(ledger.repositories)) {
    const repositoryKey = normalizeRepository(repositoryName);
    ownerSurfaceByRepository.set(repositoryKey, repository.owner_surface);
    const checkout = checkouts.get(repositoryKey);
    if (!checkout) {
      skippedRepositories.push(repositoryName);
      continue;
    }
    const tree = committed ? readCommittedSurfaces(checkout, repository.surfaces, commits[repositoryKey]) : null;
    if (tree) inspectedCommits[repositoryKey] = tree.commit;
    for (const entry of tree?.packages ?? workingPackages(checkout, repository.surfaces)) {
      const { path, surface } = entry;
      const pkg = entry.pkg ?? summarizePackage(join(checkout, path), entry.files);
      const directoryName = path.split("/").pop();
      const location = { repository: repositoryName, repositoryKey, surface, path };
      if (pkg.name && pkg.name !== directoryName) misnamed.push({ ...location, directory: directoryName, name: pkg.name });
      copies.push({ ...location, skill: pkg.name || directoryName, pkg });
    }
  }

  const bySkill = new Map();
  for (const copy of copies) {
    if (!bySkill.has(copy.skill)) bySkill.set(copy.skill, []);
    bySkill.get(copy.skill).push(copy);
  }

  const pairs = [];
  const unregistered = [];
  const ownerMissing = [];
  const ambiguous = [];
  const registryOwnerSurface = ownerSurfaceByRepository.get(registry);

  for (const [skill, holders] of [...bySkill.entries()].sort((a, b) => (a[0] < b[0] ? -1 : 1))) {
    const onSurface = (repositoryKey) =>
      holders.filter((holder) => holder.repositoryKey === repositoryKey && holder.surface === ownerSurfaceByRepository.get(repositoryKey));
    const registryCopies = onSurface(registry);
    if (registryCopies.length > 1) {
      ambiguous.push({ skill, paths: registryCopies.map((holder) => `${holder.repository}:${holder.path}`) });
      continue;
    }
    const override = ledger.owners?.[skill];
    const declaredOrigin = normalizeRepository(override?.repository ?? registryCopies[0]?.pkg.origin);
    let owner = registryCopies[0];
    if (declaredOrigin && declaredOrigin !== registry && ownerSurfaceByRepository.has(declaredOrigin)) {
      if (checkouts.has(declaredOrigin)) {
        const originCopies = onSurface(declaredOrigin);
        if (originCopies.length === 1) owner = originCopies[0];
        else ownerMissing.push({ skill, declared_origin: declaredOrigin, registry_path: registryCopies[0]?.path ?? null });
      }
    }
    if (!owner) {
      if (registryOwnerSurface) {
        unregistered.push({ skill, holders: holders.map((holder) => `${holder.repository}:${holder.path}`) });
      }
      continue;
    }
    for (const copy of holders) {
      if (copy === owner) continue;
      const comparison = classifyDifference(owner.pkg, copy.pkg);
      pairs.push({
        key: `${skill}|${copy.repository}|${copy.path}`,
        skill,
        owner_verified: !ownerSurfaceByRepository.has(declaredOrigin) || declaredOrigin === owner.repositoryKey,
        owner: { repository: owner.repository, path: owner.path, digest: owner.pkg.digest },
        copy: { repository: copy.repository, surface: copy.surface, path: copy.path, digest: copy.pkg.digest },
        difference: comparison.difference,
        changed_files: comparison.changed.length,
        only_in_owner: comparison.onlyInOwner.length,
        only_in_copy: comparison.onlyInCopy.length,
      });
    }
  }

  return { copies: copies.length, skills: bySkill.size, pairs, unregistered, ownerMissing, ambiguous, misnamed, skippedRepositories, inspectedCommits };
}

/**
 * Compare the current pairs with the recorded baseline. New drift fails; recorded drift is tolerated.
 * An entry is judged only against the owner it was recorded with, so a run that cannot see a sibling
 * repository neither clears nor widens drift that was measured against that repository.
 */
export function applyBaseline(pairs, baseline, inspectedRepositories) {
  const recorded = new Map((baseline?.entries ?? []).map((entry) => [entry.key, entry]));
  const inspected = new Set([...inspectedRepositories].map(normalizeRepository));
  const current = new Map(pairs.map((pair) => [pair.key, pair]));
  const ownerOf = (pair) => `${pair.owner.repository}:${pair.owner.path}`;
  const drifting = pairs.filter((pair) => pair.difference !== "identical");
  const fresh = drifting.filter((pair) => !recorded.has(pair.key));
  // Carry everything forward unless both sides prove a reduction in drift.
  const retained = new Map(recorded);
  const widened = [];
  const resolved = [];
  const missing = [];
  const reassigned = [];
  for (const entry of recorded.values()) {
    if (!inspected.has(normalizeRepository(entry.key.split("|")[1]))) continue;
    if (!inspected.has(normalizeRepository(entry.owner.split(":")[0]))) continue;
    const pair = current.get(entry.key);
    if (!pair) missing.push(entry);
    else if (ownerOf(pair) !== entry.owner || pair.owner_verified === false) reassigned.push(entry);
    else if (pair.difference === "identical") {
      resolved.push(entry);
      retained.delete(entry.key);
    } else {
      const change = DIFFERENCE_CLASSES.indexOf(pair.difference) - DIFFERENCE_CLASSES.indexOf(entry.difference);
      if (change > 0) widened.push(pair);
      if (change < 0) retained.set(entry.key, { ...entry, difference: pair.difference });
    }
  }
  return { drifting, fresh, widened, resolved, missing, reassigned, retained: [...retained.values()] };
}

/**
 * Rebuild the baseline from the current pairs. An entry is replaced only when both its copy and
 * its recorded owner were inspected, so a run that cannot see a sibling repository keeps the
 * drift that was measured against that repository.
 */
export function buildBaseline(pairs, commits, previous, verdict = applyBaseline(pairs, previous, Object.keys(commits))) {
  const entries = previous ? verdict.retained : verdict.drifting.map((pair) => ({
    key: pair.key, owner: `${pair.owner.repository}:${pair.owner.path}`, difference: pair.difference,
  }));
  return {
    schema_version: "1.0",
    note: "Known differences between skill copies and their owners. This list may only shrink. Regenerate with scripts/check-skill-surfaces.mjs --write-baseline after a reviewed reconciliation.",
    commits: { ...(previous?.commits ?? {}), ...commits },
    entries: entries.toSorted((a, b) => (a.key < b.key ? -1 : 1)),
  };
}

function parseArguments(argv) {
  const options = { checkouts: new Map(), strict: false, committed: false, writeBaseline: false, json: null, commits: {}, mirrors: [] };
  for (let index = 0; index < argv.length; index += 1) {
    const argument = argv[index];
    const next = () => {
      const value = argv[++index];
      if (!value || value.startsWith("--")) throw new Error(`${argument} requires a value`);
      return value;
    };
    if (argument === "--ledger") options.ledger = next();
    else if (argument === "--baseline") options.baseline = next();
    else if (argument === "--json") options.json = next();
    else if (argument === "--strict") options.strict = true;
    else if (argument === "--committed") options.committed = true;
    else if (argument === "--verify-mirror") options.mirrors.push(next());
    else if (argument === "--write-baseline") options.writeBaseline = true;
    else if (argument === "--checkout" || argument === "--commit") {
      const value = next();
      const separator = value.indexOf("=");
      if (separator < 1 || separator === value.length - 1) throw new Error(`${argument} expects owner/repository=value`);
      const repository = normalizeRepository(value.slice(0, separator));
      if (argument === "--checkout") options.checkouts.set(repository, resolve(value.slice(separator + 1)));
      else {
        options.committed = true;
        options.commits[repository] = value.slice(separator + 1);
      }
    } else throw new Error(`Unknown argument: ${argument}`);
  }
  return options;
}

function count(pairs, difference) {
  return pairs.filter((pair) => pair.difference === difference).length;
}

function verifyMirror(target, pairs) {
  const [repository, path] = target.split(":");
  if (!repository || !path || target !== `${repository}:${path}`) throw new Error("--verify-mirror expects owner/repository:path");
  const matches = pairs.filter(({ copy }) =>
    normalizeRepository(copy.repository) === normalizeRepository(repository) && copy.path === path);
  if (matches.length !== 1) return { target, status: "comparison-unavailable" };
  const [pair] = matches;
  if (!pair.owner_verified) return { target, status: "owner-unavailable", key: pair.key };
  if ([pair.owner, pair.copy].some((item) => item.path.split("/").pop() !== pair.skill))
    return { target, status: "misnamed", key: pair.key };
  return { target, status: pair.difference, key: pair.key };
}

export function main(argv, root) {
  const options = parseArguments(argv);
  const ledgerPath = resolve(root, options.ledger ?? "docs/skill-surfaces.json");
  const baselinePath = resolve(root, options.baseline ?? "docs/skill-surfaces.baseline.json");
  const ledger = JSON.parse(readFileSync(ledgerPath, "utf8"));
  const registry = normalizeRepository(ledger.registry);
  if (!options.checkouts.has(registry)) options.checkouts.set(registry, root);
  const known = new Set(Object.keys(ledger.repositories).map(normalizeRepository));
  for (const [repository, directory] of options.checkouts) {
    if (!known.has(repository) || !isDirectory(directory)) throw new Error(`Invalid checkout for ${repository}: ${directory}`);
  }
  for (const repository of Object.keys(options.commits)) {
    if (!options.checkouts.has(repository)) throw new Error(`No checkout for ${repository}`);
  }
  if (options.json && [baselinePath, ledgerPath].includes(resolve(root, options.json))) {
    throw new Error("Choose a report path separate from the ledger and baseline");
  }
  const baseline = existsSync(baselinePath) ? JSON.parse(readFileSync(baselinePath, "utf8")) : null;

  const result = inspectSurfaces(ledger, options.checkouts, options);
  const inspected = [...options.checkouts.keys()];
  const verdict = applyBaseline(result.pairs, baseline, inspected);
  const mirrors = options.mirrors.map((target) => verifyMirror(target, result.pairs));

  const report = {
    schema_version: "1.0",
    registry: ledger.registry,
    inspected_repositories: inspected,
    inspected_commits: result.inspectedCommits,
    mirror_checks: mirrors,
    skipped_repositories: result.skippedRepositories,
    totals: {
      skills: result.skills,
      copies: result.copies,
      compared_pairs: result.pairs.length,
      identical: count(result.pairs, "identical"),
      eol_only: count(result.pairs, "eol-only"),
      frontmatter_only: count(result.pairs, "frontmatter-only"),
      divergent: count(result.pairs, "divergent"),
    },
    new_drift: verdict.fresh,
    widened_drift: verdict.widened,
    missing_comparisons: verdict.missing,
    changed_owners: verdict.reassigned,
    resolved_baseline_entries: verdict.resolved.map((entry) => entry.key),
    unregistered: result.unregistered,
    owner_missing: result.ownerMissing,
    ambiguous_owner: result.ambiguous,
    misnamed: result.misnamed,
    pairs: result.pairs,
  };
  if (options.json) writeFileSync(resolve(root, options.json), `${JSON.stringify(report, null, 2)}\n`);

  const lines = [
    `Skill surfaces: ${report.totals.skills} skills, ${report.totals.copies} copies, ${report.totals.compared_pairs} copies compared with an owner.`,
    `  identical ${report.totals.identical}, eol-only ${report.totals.eol_only}, frontmatter-only ${report.totals.frontmatter_only}, divergent ${report.totals.divergent}`,
    `  recorded drift ${verdict.drifting.length - verdict.fresh.length}, new drift ${verdict.fresh.length}, widened ${verdict.widened.length}, resolved ${verdict.resolved.length}`,
    `  owner missing ${result.ownerMissing.length}, ambiguous owner ${result.ambiguous.length}`,
    `  advisory: unregistered ${result.unregistered.length}, misnamed ${result.misnamed.length}, fallback comparisons ${result.pairs.filter((pair) => !pair.owner_verified).length}`,
  ];
  if (result.skippedRepositories.length > 0) lines.push(`  not inspected: ${result.skippedRepositories.join(", ")}`);
  for (const pair of verdict.fresh) lines.push(`NEW DRIFT ${pair.key} (${pair.difference}) owner ${pair.owner.repository}:${pair.owner.path}`);
  for (const pair of verdict.widened) lines.push(`WIDENED ${pair.key} now ${pair.difference}`);
  for (const entry of verdict.missing) lines.push(`MISSING COMPARISON ${entry.key}`);
  for (const entry of verdict.reassigned) lines.push(`OWNER CHANGED ${entry.key} previously ${entry.owner}`);
  for (const mirror of mirrors) lines.push(`MIRROR ${mirror.target} ${mirror.status}`);
  for (const item of result.ownerMissing) lines.push(`OWNER MISSING ${item.skill} in ${item.declared_origin}`);
  for (const item of result.ambiguous) lines.push(`AMBIGUOUS OWNER ${item.skill}: ${item.paths.join(", ")}`);
  if (options.strict) for (const entry of verdict.resolved) lines.push(`RESOLVED ${entry.key}: review before --committed --write-baseline`);
  console.log(lines.join("\n"));

  const failed =
    verdict.fresh.length > 0 ||
    verdict.widened.length > 0 ||
    verdict.missing.length > 0 ||
    verdict.reassigned.length > 0 ||
    mirrors.some((mirror) => mirror.status !== "identical") ||
    result.ownerMissing.length > 0 ||
    result.ambiguous.length > 0 ||
    (options.strict && !options.writeBaseline && verdict.resolved.length > 0);
  if (failed) return 1;
  if (options.writeBaseline) {
    if (!baseline || !options.committed) throw new Error("Baseline updates require an existing baseline and --committed");
    const updated = buildBaseline(result.pairs, result.inspectedCommits, baseline, verdict);
    writeFileSync(baselinePath, `${JSON.stringify(updated, null, 2)}\n`);
  }
  return 0;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    process.exitCode = main(process.argv.slice(2), resolve(dirname(fileURLToPath(import.meta.url)), ".."));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 2;
  }
}
