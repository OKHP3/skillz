#!/usr/bin/env node
/**
 * test-catalog.mjs
 * Deterministic, dependency-free checks against the built catalog.json and
 * skillz.manifest.json. Run after `node scripts/build-catalog.js` (via
 * `pnpm run catalog` or the `prebuild`/`predev` hooks) — this script reads
 * the already-generated output, it does not rebuild it.
 *
 * These are structural/contract tests, not a benchmark executor: they check
 * that the evidence-contract v2 fields the build script derives are
 * internally consistent, not that any individual skill's claims are true.
 * No test here promotes or fabricates evidence — see the non-goals in the
 * PRD this implements.
 */
import { readFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'fs';
import { join, dirname, relative, resolve } from 'path';
import { tmpdir } from 'os';
import { fileURLToPath } from 'url';
import { execFileSync, execSync, spawnSync } from 'child_process';
import {
  attributionLinksOmitted,
  applyEvidencePolicy,
  extractAvoid,
  extractListItems,
  familyPurpose,
  formatApprovedCompanionRegistryReport,
  getApprovedCompanionRegistryReport,
  getStaleApprovedCompanionReferences,
  getUnresolvedCompanionReferences,
  hasSubstantiveEvidenceArtifact,
  KNOWN_UNRESOLVED_COMPANIONS,
  pruneSkillDetailFiles,
  reportUnresolvedCompanionReferences,
  validateApprovedCompanionReferences,
  syncManifestFamilies,
} from './build-catalog.js';
import { readSkillMigrations, validateMigrationCatalog } from '../../../scripts/skill-migrations.mjs';
import { CAPABILITIES, computeCapabilities } from './capabilities.mjs';
import './test-attribution-policy.mjs';
import './test-catalog-discovery.mjs';
import './test-manifest-inventory.mjs';
import './test-evidence-status.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
// Distribution families and the manifest live at the workspace root. Keep
// the generated Forge artifact separate from those source files while making
// all assertions against the paths that ship in the repository.
const REPO_ROOT = join(__dirname, '..', '..', '..');
const WORKSPACE_ROOT = REPO_ROOT;
const FORGE_ROOT = join(__dirname, '..');
// The release workflow leaves these unset and tests the tracked generated
// assets. Local integrity validation supplies isolated paths so it can test a
// fresh build, including manifest synchronization, without changing release
// metadata in the checkout.
const GENERATED_PUBLIC_DIR = process.env.FORGE_PUBLIC_DIR
  ? resolve(FORGE_ROOT, process.env.FORGE_PUBLIC_DIR)
  : join(FORGE_ROOT, 'public');
const CATALOG_PATH = join(GENERATED_PUBLIC_DIR, 'data', 'catalog.json');
const SUMMARY_PATH = join(GENERATED_PUBLIC_DIR, 'data', 'project-summary.json');
const MANIFEST_PATH = process.env.FORGE_MANIFEST_PATH
  ? resolve(REPO_ROOT, process.env.FORGE_MANIFEST_PATH)
  : join(REPO_ROOT, 'skillz.manifest.json');

let catalog, manifest;
try {
  catalog = JSON.parse(readFileSync(CATALOG_PATH, 'utf-8'));
} catch (err) {
  console.error(`FATAL: could not read ${CATALOG_PATH} — run \`node scripts/build-catalog.js\` first.\n${err.message}`);
  process.exit(1);
}
try {
  manifest = JSON.parse(readFileSync(MANIFEST_PATH, 'utf-8'));
} catch (err) {
  console.error(`FATAL: could not read ${MANIFEST_PATH}.\n${err.message}`);
  process.exit(1);
}

// The local integrity-runner regression only needs the child process to prove
// that the isolated build outputs can be loaded, and to provide a controlled
// validation failure. Keep that subprocess smoke mode separate from the full
// catalog suite so the suite does not recursively run itself for several
// minutes.
if (process.env.CATALOG_INTEGRITY_RUNNER_SMOKE === '1') {
  if (process.env.CATALOG_INTEGRITY_REMOVE_OUTPUT_BEFORE_CLEANUP === '1') {
    // Force the parent runner's real, non-forced rmSync to see ENOENT.
    rmSync(dirname(GENERATED_PUBLIC_DIR), { recursive: true });
  }
  if (process.env.CATALOG_INTEGRITY_FORCE_TEST_FAILURE === '1') {
    console.error('controlled catalog validation failure fixture');
    process.exit(1);
  }
  console.log('Catalog integrity runner smoke validation passed.');
  process.exit(0);
}

let passed = 0;
let failed = 0;
const failures = [];

function test(name, fn) {
  try {
    fn();
    passed++;
    console.log(`  ✓ ${name}`);
  } catch (err) {
    failed++;
    failures.push({ name, message: err.message });
    console.log(`  ✗ ${name}\n      ${err.message}`);
  }
}

function assert(cond, message) {
  if (!cond) throw new Error(message);
}

const RELEASE_READINESS = new Set([
  'needs-contract-work', 'needs-live-evidence', 'ready-for-supervised-use', 'ready-for-peer-review', 'published',
]);
const EVIDENCE_V2_STATUSES = new Set(['live', 'analytical', 'historical', 'not-run', 'none']);
const EVIDENCE_V1_STATUSES = new Set(['live', 'historical', 'analytical', 'local-checks', 'designed', 'not-run', 'none']);
const MATURITY_SOURCES = new Set(['explicit-frontmatter', 'evidence-policy', 'fallback-structure']);

console.log(`Testing catalog: ${catalog.skillCount} skills, ${catalog.families.length} families\n`);

// 1. Catalog is non-empty and internally consistent on top-level counts.
test('catalog.skillCount matches catalog.skills.length', () => {
  assert(catalog.skillCount === catalog.skills.length,
    `skillCount=${catalog.skillCount} but skills.length=${catalog.skills.length}`);
  assert(catalog.skillCount > 0, 'catalog has zero skills');
});

// 2. Every skill has a family that exists in catalog.families.
test('every skill.family resolves to a real Family entry', () => {
  const familyNames = new Set(catalog.families.map(f => f.name));
  for (const s of catalog.skills) {
    assert(familyNames.has(s.family), `skill "${s.name}" has unknown family "${s.family}"`);
  }
});

// 3. Family skillCount / skills[] agree with the actual skill list (A2-adjacent).
test('Family.skillCount and Family.skills[] match actual per-family skill counts', () => {
  for (const f of catalog.families) {
    const actual = catalog.skills.filter(s => s.family === f.name);
    assert(f.skillCount === actual.length,
      `family "${f.name}" says skillCount=${f.skillCount} but ${actual.length} skills reference it`);
    assert(f.skills.length === actual.length,
      `family "${f.name}" skills[] has ${f.skills.length} entries, expected ${actual.length}`);
  }
});

// 4. A2: skillz.manifest.json counts are in lockstep with the catalog that was
// just built, not stale numbers from a prior run.
test('manifest maturityCounts sum to distributionSkillCount, matching catalog.skillCount', () => {
  assert(manifest.distributionSkillCount === catalog.skillCount,
    `manifest.distributionSkillCount=${manifest.distributionSkillCount} !== catalog.skillCount=${catalog.skillCount}`);
  const sum = Object.values(manifest.maturityCounts || {}).reduce((a, b) => a + b, 0);
  assert(sum === manifest.distributionSkillCount,
    `maturityCounts sum to ${sum}, expected ${manifest.distributionSkillCount}`);
});

test('manifest distributionFamilyCount matches catalog family count', () => {
  assert(manifest.distributionFamilyCount === catalog.families.length,
    `manifest.distributionFamilyCount=${manifest.distributionFamilyCount} !== ${catalog.families.length}`);
});

test('manifest activeFamilyCount matches catalog family count', () => {
  assert(manifest.activeFamilyCount === catalog.families.length,
    `manifest.activeFamilyCount=${manifest.activeFamilyCount} !== ${catalog.families.length}`);
});

test('manifest family membership matches every canonical catalog skill', () => {
  assert(JSON.stringify(manifest.families) === JSON.stringify(syncManifestFamilies(manifest, catalog)),
    'Manifest family membership differs from the generated canonical catalog');
});

test('manifest family synchronization removes stale members and preserves authored metadata', () => {
  const result = syncManifestFamilies({ families: [
    { name: 'universal', status: 'draftable', note: 'Retain this note', skills: ['old'] },
    { name: 'retired-family', skills: ['retired'] },
  ] }, {
    families: [{ name: 'universal' }, { name: 'replit' }],
    skills: [{ family: 'universal', name: 'current' }, { family: 'replit', name: 'janitor' }],
  });
  assert(JSON.stringify(result) === JSON.stringify([
    { name: 'universal', status: 'draftable', note: 'Retain this note', skills: ['current'] },
    { name: 'replit', skills: ['janitor'] },
  ]), 'Family sync must derive membership and preserve existing family metadata');
});

test('every migration resolves to one current skill and creates no installable alias', () => {
  validateMigrationCatalog(readSkillMigrations(REPO_ROOT), catalog.skills);
});

// 5. Vocabulary reconciliation: v1 evidenceStatus and v2 evidence.status use
// their own distinct enums and are NOT silently merged into one field.
test('v1 evidenceStatus and v2 evidence.status use their own distinct (non-merged) vocabularies', () => {
  for (const s of catalog.skills) {
    assert(EVIDENCE_V1_STATUSES.has(s.evidenceStatus),
      `skill "${s.name}" has invalid v1 evidenceStatus "${s.evidenceStatus}"`);
    assert(EVIDENCE_V2_STATUSES.has(s.evidence.status),
      `skill "${s.name}" has invalid v2 evidence.status "${s.evidence.status}"`);
  }
});

// 6. Rule 7: a `live` v2 evidence record must carry evaluatedSkillVersion and
// lastEvidenceDate — the build already throws on violation, but re-assert on
// the shipped artifact in case a future change bypasses the build-time check.
test('every "live" evidence.status has evaluatedSkillVersion and lastEvidenceDate (rule 7)', () => {
  for (const s of catalog.skills) {
    if (s.evidence.status === 'live') {
      assert(!!s.evidence.evaluatedSkillVersion, `skill "${s.name}" is live but missing evaluatedSkillVersion`);
      assert(!!s.evidence.lastEvidenceDate, `skill "${s.name}" is live but missing lastEvidenceDate`);
    }
  }
});

// 7. Rule 8: non-Community packages carry the full Foundry baseline unless a
// declared context-agnostic social-posting package uses the narrow public
// artifact exception. The build throws if violated; re-check the shipped data.
test('every non-community skill has required package metadata (rule 8)', () => {
  for (const s of catalog.skills) {
    if (s.family === 'community') continue;
    assert(!!s.version, `skill "${s.name}" (family ${s.family}) is missing version`);
    const omitted = attributionLinksOmitted(s.packageMetadata.attributionLinks);
    const fields = s.packageMetadata.publicArtifact || omitted
      ? ['author', 'category', 'origin', 'inScope', 'outOfScope']
      : ['author', 'category', 'origin', 'homepage', 'authorGithub', 'inScope', 'outOfScope'];
    for (const field of fields) {
      assert(!!s.packageMetadata[field], `skill "${s.name}" is missing packageMetadata.${field}`);
    }
    if (s.packageMetadata.publicArtifact) {
      assert(s.family === 'social-posting', `skill "${s.name}" uses publicArtifact outside social-posting`);
      assert(!s.packageMetadata.homepage, `skill "${s.name}" publicArtifact metadata must not include homepage`);
      assert(!s.packageMetadata.authorGithub, `skill "${s.name}" publicArtifact metadata must not include authorGithub`);
    }
    if (omitted) {
      assert(!s.packageMetadata.homepage && !s.packageMetadata.authorGithub,
        `skill "${s.name}" declares omitted attribution but retains links`);
    }
  }
});

// 8. releaseReadiness is always one of the 5 documented buckets — a derived
// UI field, never a raw stored maturity/evidence value.
test('releaseReadiness is always one of the 5 documented buckets', () => {
  for (const s of catalog.skills) {
    assert(RELEASE_READINESS.has(s.releaseReadiness),
      `skill "${s.name}" has invalid releaseReadiness "${s.releaseReadiness}"`);
  }
});

// 9. maturitySource is always a declared enum value (documents the known gap
// that "evidence-policy" has no derivation logic yet, rather than silently
// producing an undefined/invalid value).
test('maturitySource is always one of the declared enum values', () => {
  for (const s of catalog.skills) {
    assert(MATURITY_SOURCES.has(s.maturitySource),
      `skill "${s.name}" has invalid maturitySource "${s.maturitySource}"`);
  }
});

// 10. Sorting by version does not throw and produces a stable total order
// even with missing versions (spec 6.5 test: version sort must not crash on
// partially-versioned data, and un-versioned skills sort deterministically).
test('version-comparable sort handles missing versions without throwing', () => {
  function compareVersions(a, b) {
    const pa = a.split('.').map(n => parseInt(n, 10) || 0);
    const pb = b.split('.').map(n => parseInt(n, 10) || 0);
    for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
      const diff = (pa[i] ?? 0) - (pb[i] ?? 0);
      if (diff !== 0) return diff;
    }
    return 0;
  }
  const sorted = [...catalog.skills].sort((a, b) => {
    if (!a.version && !b.version) return a.name.localeCompare(b.name);
    if (!a.version) return 1;
    if (!b.version) return -1;
    return compareVersions(b.version, a.version);
  });
  assert(sorted.length === catalog.skills.length, 'version sort dropped or duplicated entries');
  // versioned skills must precede all unversioned skills
  const firstUnversionedIdx = sorted.findIndex(s => !s.version);
  if (firstUnversionedIdx !== -1) {
    for (let i = firstUnversionedIdx; i < sorted.length; i++) {
      assert(!sorted[i].version, `unversioned skill "${sorted[firstUnversionedIdx].name}" sorted before a versioned skill`);
    }
  }
});

// 11. A7: tags/topics are real arrays derived from source frontmatter, not a
// permanently-empty dead field.
test('tags/topics are arrays (A7: not a hardcoded dead field)', () => {
  let anyPopulated = false;
  for (const s of catalog.skills) {
    assert(Array.isArray(s.tags), `skill "${s.name}" tags is not an array`);
    assert(Array.isArray(s.topics), `skill "${s.name}" topics is not an array`);
    if (s.tags.length > 0 || s.topics.length > 0) anyPopulated = true;
  }
  assert(anyPopulated, 'no skill in the catalog has any tags or topics populated — check frontmatter parsing');
});

// 11b. Governance guard: every companion reference a skill's body points to
// must resolve to a real skill name in this catalog. extractCompanions()
// pulls `okhp3-...` back-tick references straight from SKILL.md prose with
// no way to know if the name is real, so a typo or an unpropagated rename
// (e.g. a skill referencing an old/misspelled sibling name) otherwise ships
// silently — the pathway view just drops the link with no build signal.
// This is a hard failure, not a warning: any legitimate forward-looking or
// cross-repo companion reference should be added to KNOWN_UNRESOLVED_COMPANIONS
// in build-catalog.js with a comment explaining why, rather than passing silently.
test('every companion reference resolves to a real skill (or is an explicitly documented exception)', () => {
  const unresolved = getUnresolvedCompanionReferences(catalog.skills)
    .map(({ skill, companionName }) => `${skill.path} -> "${companionName}"`);
  assert(unresolved.length === 0,
    `${unresolved.length} unresolved companion reference(s) found (misspelled/renamed skill, or a missing ` +
    `KNOWN_UNRESOLVED_COMPANIONS entry if intentional): ${unresolved.join(', ')}`);
});

test('approved unresolved companion references are excluded from build warnings', () => {
  const unresolved = getUnresolvedCompanionReferences([...KNOWN_UNRESOLVED_COMPANIONS].map(reference => {
    const separator = reference.indexOf('::');
    return {
      name: 'fixture-skill',
      path: reference.slice(0, separator),
      companions: [reference.slice(separator + 2)],
    };
  }));
  assert(unresolved.length === 0,
    `approved companions should not be reported as unresolved: ${unresolved.map(
      ({ companionName }) => companionName
    ).join(', ')}`);
});

test('the shipped catalog has no stale approved companion registry entries', () => {
  let error;
  try {
    validateApprovedCompanionReferences(catalog.skills);
  } catch (err) {
    error = err;
  }
  assert(!error, error?.message || 'approved companion registry contains stale entries');
});

test('approved companion registry entries must match a source contract and declaration', () => {
  const approvedReferences = new Map([
    ['future/missing/SKILL.md::okhp3-deferred-capability', { kind: 'deferred' }],
    ['future/existing/SKILL.md::okhp3-renamed-capability', { kind: 'deferred' }],
    ['future/existing/SKILL.md::okhp3-still-declared', { kind: 'deferred' }],
  ]);
  const skills = [
    {
      path: 'future/existing/SKILL.md',
      companions: ['okhp3-old-capability', 'okhp3-still-declared'],
    },
  ];

  const stale = getStaleApprovedCompanionReferences(skills, approvedReferences);
  assert(stale.length === 2, `expected two stale approved entries, got ${stale.length}`);
  assert(
    stale[0].reference === 'future/missing/SKILL.md::okhp3-deferred-capability' &&
      stale[0].reason.includes('source contract "future/missing/SKILL.md" no longer exists'),
    `missing source contract was not identified precisely: ${JSON.stringify(stale[0])}`
  );
  assert(
    stale[1].reference === 'future/existing/SKILL.md::okhp3-renamed-capability' &&
      stale[1].reason.includes('no longer declares companion "okhp3-renamed-capability"'),
    `removed companion declaration was not identified precisely: ${JSON.stringify(stale[1])}`
  );
  assert(
    !stale.some(({ reference }) => reference.endsWith('::okhp3-still-declared')),
    'an approved entry whose source declaration still exists must remain valid'
  );

  let error;
  try {
    validateApprovedCompanionReferences(skills, approvedReferences);
  } catch (err) {
    error = err;
  }
  assert(error, 'stale approved entries must fail catalog validation');
  assert(
    error.message.includes('future/missing/SKILL.md::okhp3-deferred-capability') &&
      error.message.includes('future/existing/SKILL.md::okhp3-renamed-capability') &&
      error.message.includes('Remove the stale registry key or update it'),
    `validation failure did not identify stale keys and cleanup guidance: ${error.message}`
  );
});

test('approved companion registry report is deterministic and identifies stale edits', () => {
  const approvedReferences = new Map([
    ['z/source/SKILL.md::okhp3-valid-companion', {
      kind: 'project-local',
      label: 'Project-local',
      explanation: 'A valid project-local companion.',
    }],
    ['a/missing/SKILL.md::okhp3-missing-companion', {
      kind: 'deferred',
      label: 'Deferred',
      explanation: 'A deferred companion whose source was removed.',
    }],
    ['m/source/SKILL.md::okhp3-removed-companion', {
      kind: 'deferred',
      label: 'Deferred',
      explanation: 'A deferred companion whose declaration was renamed.',
    }],
  ]);
  const skills = [
    {
      path: 'z/source/SKILL.md',
      companions: ['okhp3-valid-companion'],
    },
    {
      path: 'm/source/SKILL.md',
      companions: ['okhp3-renamed-companion'],
    },
  ];

  const report = getApprovedCompanionRegistryReport(skills, approvedReferences);
  assert(
    report.map(entry => entry.registryKey).join('|') ===
      'a/missing/SKILL.md::okhp3-missing-companion|m/source/SKILL.md::okhp3-removed-companion|z/source/SKILL.md::okhp3-valid-companion',
    `approved companion registry report was not sorted deterministically: ${JSON.stringify(report)}`,
  );

  const missing = report[0];
  assert(
    missing.status === 'stale' &&
      missing.sourcePath === 'a/missing/SKILL.md' &&
      missing.companionName === 'okhp3-missing-companion' &&
      missing.kind === 'deferred' &&
      missing.explanation === 'A deferred companion whose source was removed.' &&
      missing.reason === 'source contract "a/missing/SKILL.md" no longer exists',
    `missing-source registry entry was not fully reported: ${JSON.stringify(missing)}`,
  );

  const renamed = report[1];
  assert(
    renamed.status === 'stale' &&
      renamed.reason ===
        'source contract "m/source/SKILL.md" no longer declares companion "okhp3-removed-companion"',
    `renamed declaration registry entry was not flagged: ${JSON.stringify(renamed)}`,
  );

  const valid = report[2];
  assert(
    valid.status === 'valid' &&
      valid.kind === 'project-local' &&
      valid.explanation === 'A valid project-local companion.' &&
      valid.reason === null,
    `valid registry entry was not reported as valid: ${JSON.stringify(valid)}`,
  );

  const formatted = formatApprovedCompanionRegistryReport(skills, approvedReferences);
  assert(
    formatted.indexOf('a/missing/SKILL.md::okhp3-missing-companion') <
      formatted.indexOf('m/source/SKILL.md::okhp3-removed-companion') &&
      formatted.indexOf('m/source/SKILL.md::okhp3-removed-companion') <
      formatted.indexOf('z/source/SKILL.md::okhp3-valid-companion') &&
      formatted.includes('STALE: a/missing/SKILL.md::okhp3-missing-companion') &&
      formatted.includes('source contract "m/source/SKILL.md" no longer declares companion "okhp3-removed-companion"') &&
      formatted.includes('VALID: z/source/SKILL.md::okhp3-valid-companion'),
    `formatted approved companion registry report was incomplete:\n${formatted}`,
  );
});

test('a genuinely broken companion reference remains unresolved', () => {
  const unresolved = getUnresolvedCompanionReferences([{
    name: 'fixture-skill',
    path: 'fixture/SKILL.md',
    companions: ['okhp3-companion-that-does-not-exist'],
  }]);
  assert(unresolved.length === 1,
    'a companion name missing from the catalog must remain unresolved');
  assert(unresolved[0].companionName === 'okhp3-companion-that-does-not-exist',
    `unexpected unresolved companion: ${unresolved[0].companionName}`);
});

test('builder companion diagnostics omit approved references and report every broken one', () => {
  const approvedFixtures = [...KNOWN_UNRESOLVED_COMPANIONS].map(reference => {
    const separator = reference.indexOf('::');
    return {
      name: 'fixture-skill',
      path: reference.slice(0, separator),
      companions: [reference.slice(separator + 2)],
    };
  });
  const approvedWarnings = [];
  const approvedSummaries = [];
  const approvedUnresolved = reportUnresolvedCompanionReferences(approvedFixtures, {
    writeWarning: (message) => approvedWarnings.push(message),
    writeSummary: (message) => approvedSummaries.push(message),
  });
  assert(approvedUnresolved.length === 0,
    `approved companions should not be unresolved in the builder diagnostic path: ${approvedUnresolved.length}`);
  assert(approvedWarnings.length === 0,
    `approved companions emitted unexpected warnings: ${approvedWarnings.join('')}`);
  assert(approvedSummaries.length === 0,
    `approved companions emitted an unresolved warning count: ${approvedSummaries.join('')}`);

  const brokenFixtures = [
    {
      path: 'fixture/broken-companion/first/SKILL.md',
      name: 'okhp3-first-companion-that-does-not-exist',
    },
    {
      path: 'fixture/broken-companion/second/SKILL.md',
      name: 'okhp3-second-companion-that-does-not-exist',
    },
  ];
  const brokenWarnings = [];
  const brokenSummaries = [];
  const brokenUnresolved = reportUnresolvedCompanionReferences(brokenFixtures.map(({ path, name }) => ({
    name: 'fixture-skill',
    path,
    companions: [name],
  })), {
    writeWarning: (message) => brokenWarnings.push(message),
    writeSummary: (message) => brokenSummaries.push(message),
  });
  assert(brokenUnresolved.length === brokenFixtures.length,
    `expected ${brokenFixtures.length} broken companions in the builder diagnostic path, got ${brokenUnresolved.length}`);
  assert(brokenWarnings.length === brokenFixtures.length,
    `expected one builder warning per broken companion, got ${brokenWarnings.length}`);
  for (const { path, name } of brokenFixtures) {
    assert(
      brokenWarnings.some(message => message.includes(path) && message.includes(name)),
      `builder warning should contain source path "${path}" and companion name "${name}": ${brokenWarnings.join('')}`
    );
  }
  assert(
    brokenSummaries.length === 1 &&
      brokenSummaries[0] === '  ⚠ 2 unresolved companion reference(s) — see warnings above.',
    `builder summary should report exactly two unresolved companions: ${brokenSummaries.join('')}`
  );
});

test('a real catalog build preserves companion diagnostics across the subprocess boundary', () => {
  const outputRoot = mkdtempSync(join(tmpdir(), 'catalog-companion-build-output-'));
  const brokenCompanion = 'okhp3-catalog-subprocess-broken-companion';
  const buildScript = join(FORGE_ROOT, 'scripts', 'build-catalog.js');
  let fixtureRoot;

  const runBuild = () => spawnSync(process.execPath, [buildScript], {
    cwd: WORKSPACE_ROOT,
    env: {
      ...process.env,
      FORGE_PUBLIC_DIR: outputRoot,
      FORGE_SKIP_MANIFEST_SYNC: '1',
      ALLOW_SHALLOW_CATALOG_BUILD: '1',
    },
    encoding: 'utf8',
  });

  try {
    const approvedResult = runBuild();
    const approvedStdout = approvedResult.stdout || '';
    const approvedStderr = approvedResult.stderr || '';
    const approvedOutput = `${approvedStdout}\n${approvedStderr}`;
    assert(approvedResult.status === 0,
      `expected the catalog build with approved exceptions to succeed, got exit code ` +
      `${approvedResult.status}\nstdout:\n${approvedStdout}\nstderr:\n${approvedStderr}`);
    assert(!approvedOutput.includes('unresolved companion reference(s)'),
      `approved companion exceptions produced an unresolved warning count:\n${approvedOutput}`);

    fixtureRoot = mkdtempSync(join(REPO_ROOT, 'community', 'catalog-companion-smoke-'));
    const fixtureSkillPath = join(fixtureRoot, 'SKILL.md');
    writeFileSync(fixtureSkillPath, `---
name: okhp3-catalog-subprocess-fixture
description: "Temporary catalog build fixture."
---

# Catalog subprocess fixture

This fixture references the broken companion \`${brokenCompanion}\`.
`, 'utf8');

    const result = runBuild();
    const stdout = result.stdout || '';
    const stderr = result.stderr || '';
    const fixturePath = relative(REPO_ROOT, fixtureSkillPath).replace(/\\/g, '/');

    assert(result.status === 0,
      `expected the isolated catalog build to succeed, got exit code ${result.status}\n` +
      `stdout:\n${stdout}\nstderr:\n${stderr}`);
    assert(
      stderr.includes(`[catalog warn] ${fixturePath}: companion "${brokenCompanion}"`) &&
        stderr.includes('does not match any skill in the catalog'),
      `broken companion warning should contain source path "${fixturePath}" and name ` +
      `"${brokenCompanion}":\n${stderr}`
    );
    assert(
      stdout.includes('⚠ 1 unresolved companion reference(s) — see warnings above.'),
      `the subprocess summary should report exactly one broken companion:\n${stdout}`
    );
    assert(existsSync(join(outputRoot, 'data', 'catalog.json')),
      'isolated build did not write its catalog output');
  } finally {
    if (fixtureRoot) rmSync(fixtureRoot, { recursive: true, force: true });
    rmSync(outputRoot, { recursive: true, force: true });
  }
});

test('a real catalog build fails on a stale approved companion registry entry without mutating the checkout', () => {
  const passingOutputRoot = mkdtempSync(join(tmpdir(), 'catalog-stale-companion-passing-output-'));
  const failingOutputRoot = mkdtempSync(join(tmpdir(), 'catalog-stale-companion-failing-output-'));
  const cloneParent = mkdtempSync(join(tmpdir(), 'catalog-stale-companion-clone-'));
  const staleReference = 'universal/okhp3-project-compass/SKILL.md::okhp3-process-capture';
  const [staleSourcePath] = staleReference.split('::');
  const buildScript = join(FORGE_ROOT, 'scripts', 'build-catalog.js');
  const sourcePathInWorkspace = join(WORKSPACE_ROOT, staleSourcePath);
  let clonePath;

  const runBuild = (cwd, outputRoot) => spawnSync(
    process.execPath,
    [join(cwd, 'artifacts', 'forge', 'scripts', 'build-catalog.js')],
    {
      cwd,
      env: {
        ...process.env,
        FORGE_PUBLIC_DIR: outputRoot,
        FORGE_SKIP_MANIFEST_SYNC: '1',
        ALLOW_SHALLOW_CATALOG_BUILD: '1',
      },
      encoding: 'utf8',
    }
  );

  try {
    assert(existsSync(sourcePathInWorkspace),
      `stale-companion fixture source contract is missing from the working tree: ${staleSourcePath}`);

    const passingResult = spawnSync(process.execPath, [buildScript], {
      cwd: WORKSPACE_ROOT,
      env: {
        ...process.env,
        FORGE_PUBLIC_DIR: passingOutputRoot,
        FORGE_SKIP_MANIFEST_SYNC: '1',
        ALLOW_SHALLOW_CATALOG_BUILD: '1',
      },
      encoding: 'utf8',
    });
    assert(passingResult.status === 0,
      `expected the unmodified catalog build to succeed, got exit code ${passingResult.status}\n` +
      `stdout:\n${passingResult.stdout}\nstderr:\n${passingResult.stderr}`);
    assert(existsSync(join(passingOutputRoot, 'data', 'catalog.json')),
      'the passing fixture build did not write its catalog output');

    clonePath = join(cloneParent, 'fixture-clone');
    execSync(`git clone --no-local --quiet file://${WORKSPACE_ROOT} ${JSON.stringify(clonePath)}`, {
      encoding: 'utf8',
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    const clonedSourcePath = join(clonePath, staleSourcePath);
    assert(existsSync(clonedSourcePath),
      `isolated clone is missing the approved source contract: ${staleSourcePath}`);
    rmSync(clonedSourcePath);
    assert(existsSync(sourcePathInWorkspace),
      `the stale-companion fixture mutated the working tree: ${staleSourcePath}`);

    const failingResult = runBuild(clonePath, failingOutputRoot);
    const output = `${failingResult.stdout || ''}\n${failingResult.stderr || ''}`;
    assert(failingResult.status !== 0,
      `expected the stale approved companion build to fail, got exit code ${failingResult.status}\n` +
      `stdout:\n${failingResult.stdout}\nstderr:\n${failingResult.stderr}`);
    assert(
      output.includes(staleReference) &&
        output.includes(`source contract "${staleSourcePath}" no longer exists`) &&
        output.includes('Remove the stale registry key or update it'),
      `stale approved companion failure did not include the exact registry key, reason, and cleanup guidance:\n${output}`
    );
  } finally {
    rmSync(cloneParent, { recursive: true, force: true });
    rmSync(passingOutputRoot, { recursive: true, force: true });
    rmSync(failingOutputRoot, { recursive: true, force: true });
  }

  assert(!existsSync(cloneParent), 'isolated stale-companion clone was not cleaned up');
  assert(!existsSync(passingOutputRoot), 'passing catalog build output was not cleaned up');
  assert(!existsSync(failingOutputRoot), 'failing catalog build output was not cleaned up');
});

test('a real catalog build fails when an approved companion declaration is renamed without mutating the checkout', () => {
  const passingOutputRoot = mkdtempSync(join(tmpdir(), 'catalog-renamed-companion-passing-output-'));
  const failingOutputRoot = mkdtempSync(join(tmpdir(), 'catalog-renamed-companion-failing-output-'));
  const cloneParent = mkdtempSync(join(tmpdir(), 'catalog-renamed-companion-clone-'));
  const staleCompanion = 'okhp3-process-capture';
  const renamedCompanion = 'okhp3-process-capture-renamed';
  const staleReference = `universal/okhp3-project-compass/SKILL.md::${staleCompanion}`;
  const [sourcePath] = staleReference.split('::');
  const buildScript = join(FORGE_ROOT, 'scripts', 'build-catalog.js');
  const sourcePathInWorkspace = join(WORKSPACE_ROOT, sourcePath);
  let clonePath;

  const runBuild = (cwd, outputRoot) => spawnSync(
    process.execPath,
    [join(cwd, 'artifacts', 'forge', 'scripts', 'build-catalog.js')],
    {
      cwd,
      env: {
        ...process.env,
        FORGE_PUBLIC_DIR: outputRoot,
        FORGE_SKIP_MANIFEST_SYNC: '1',
        ALLOW_SHALLOW_CATALOG_BUILD: '1',
      },
      encoding: 'utf8',
    }
  );

  try {
    assert(existsSync(sourcePathInWorkspace),
      `renamed-companion fixture source contract is missing from the working tree: ${sourcePath}`);

    const passingResult = spawnSync(process.execPath, [buildScript], {
      cwd: WORKSPACE_ROOT,
      env: {
        ...process.env,
        FORGE_PUBLIC_DIR: passingOutputRoot,
        FORGE_SKIP_MANIFEST_SYNC: '1',
        ALLOW_SHALLOW_CATALOG_BUILD: '1',
      },
      encoding: 'utf8',
    });
    assert(passingResult.status === 0,
      `expected the unmodified catalog build to succeed, got exit code ${passingResult.status}\n` +
      `stdout:\n${passingResult.stdout}\nstderr:\n${passingResult.stderr}`);
    assert(existsSync(join(passingOutputRoot, 'data', 'catalog.json')),
      'the passing fixture build did not write its catalog output');

    clonePath = join(cloneParent, 'fixture-clone');
    execSync(`git clone --no-local --quiet file://${WORKSPACE_ROOT} ${JSON.stringify(clonePath)}`, {
      encoding: 'utf8',
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    const clonedSourcePath = join(clonePath, sourcePath);
    assert(existsSync(clonedSourcePath),
      `isolated clone is missing the approved source contract: ${sourcePath}`);

    const sourceText = readFileSync(clonedSourcePath, 'utf8');
    const renamedSourceText = sourceText.replaceAll(
      `\`${staleCompanion}\``,
      `\`${renamedCompanion}\``
    );
    assert(renamedSourceText !== sourceText,
      `isolated clone source contract does not declare the approved companion "${staleCompanion}"`);
    writeFileSync(clonedSourcePath, renamedSourceText, 'utf8');
    assert(existsSync(clonedSourcePath),
      `renamed companion fixture removed the source contract: ${sourcePath}`);

    const failingResult = runBuild(clonePath, failingOutputRoot);
    const output = `${failingResult.stdout || ''}\n${failingResult.stderr || ''}`;
    assert(failingResult.status !== 0,
      `expected the renamed approved companion build to fail, got exit code ${failingResult.status}\n` +
      `stdout:\n${failingResult.stdout}\nstderr:\n${failingResult.stderr}`);
    assert(
      output.includes(staleReference) &&
        output.includes(`source contract "${sourcePath}" no longer declares companion "${staleCompanion}"`) &&
        output.includes('Remove the stale registry key or update it'),
      `renamed approved companion failure did not include the exact registry key, source contract, and cleanup guidance:\n${output}`
    );
  } finally {
    rmSync(cloneParent, { recursive: true, force: true });
    rmSync(passingOutputRoot, { recursive: true, force: true });
    rmSync(failingOutputRoot, { recursive: true, force: true });
  }

  assert(!existsSync(cloneParent), 'isolated renamed-companion clone was not cleaned up');
  assert(!existsSync(passingOutputRoot), 'passing catalog build output was not cleaned up');
  assert(!existsSync(failingOutputRoot), 'failing catalog build output was not cleaned up');
});

test('a real catalog build reports every stale approved companion entry in one disposable checkout', () => {
  const passingOutputRoot = mkdtempSync(join(tmpdir(), 'catalog-multi-stale-passing-output-'));
  const failingOutputRoot = mkdtempSync(join(tmpdir(), 'catalog-multi-stale-failing-output-'));
  const cloneParent = mkdtempSync(join(tmpdir(), 'catalog-multi-stale-clone-'));
  const missingReference = 'universal/okhp3-project-compass/SKILL.md::okhp3-process-capture';
  const renamedCompanion = 'okhp3-notion-comments-and-discussions';
  const renamedReference = `notion/okhp3-notion-identity-resolution/SKILL.md::${renamedCompanion}`;
  const [missingSourcePath] = missingReference.split('::');
  const [renamedSourcePath] = renamedReference.split('::');
  const buildScript = join(FORGE_ROOT, 'scripts', 'build-catalog.js');
  let clonePath;

  const runBuild = (cwd, outputRoot) => spawnSync(
    process.execPath,
    [join(cwd, 'artifacts', 'forge', 'scripts', 'build-catalog.js')],
    {
      cwd,
      env: {
        ...process.env,
        FORGE_PUBLIC_DIR: outputRoot,
        FORGE_SKIP_MANIFEST_SYNC: '1',
        ALLOW_SHALLOW_CATALOG_BUILD: '1',
      },
      encoding: 'utf8',
    }
  );

  try {
    for (const sourcePath of [missingSourcePath, renamedSourcePath]) {
      assert(existsSync(join(WORKSPACE_ROOT, sourcePath)),
        `multi-stale fixture source contract is missing from the working tree: ${sourcePath}`);
    }

    const passingResult = spawnSync(process.execPath, [buildScript], {
      cwd: WORKSPACE_ROOT,
      env: {
        ...process.env,
        FORGE_PUBLIC_DIR: passingOutputRoot,
        FORGE_SKIP_MANIFEST_SYNC: '1',
        ALLOW_SHALLOW_CATALOG_BUILD: '1',
      },
      encoding: 'utf8',
    });
    assert(passingResult.status === 0,
      `expected the unmodified catalog build to succeed, got exit code ${passingResult.status}\n` +
      `stdout:\n${passingResult.stdout}\nstderr:\n${passingResult.stderr}`);
    assert(existsSync(join(passingOutputRoot, 'data', 'catalog.json')),
      'the passing multi-stale fixture build did not write its catalog output');

    clonePath = join(cloneParent, 'fixture-clone');
    execSync(`git clone --no-local --quiet file://${WORKSPACE_ROOT} ${JSON.stringify(clonePath)}`, {
      encoding: 'utf8',
      stdio: ['pipe', 'pipe', 'pipe'],
    });

    const clonedMissingSourcePath = join(clonePath, missingSourcePath);
    assert(existsSync(clonedMissingSourcePath),
      `isolated clone is missing the source contract to remove: ${missingSourcePath}`);
    rmSync(clonedMissingSourcePath);

    const clonedRenamedSourcePath = join(clonePath, renamedSourcePath);
    assert(existsSync(clonedRenamedSourcePath),
      `isolated clone is missing the source contract to rename: ${renamedSourcePath}`);
    const sourceText = readFileSync(clonedRenamedSourcePath, 'utf8');
    const renamedSourceText = sourceText.replaceAll(
      `\`${renamedCompanion}\``,
      `\`${renamedCompanion}-renamed\``
    );
    assert(renamedSourceText !== sourceText,
      `isolated clone source contract does not declare the approved companion "${renamedCompanion}"`);
    writeFileSync(clonedRenamedSourcePath, renamedSourceText, 'utf8');

    const failingResult = runBuild(clonePath, failingOutputRoot);
    const output = `${failingResult.stdout || ''}\n${failingResult.stderr || ''}`;
    assert(failingResult.status !== 0,
      `expected the multi-stale approved companion build to fail, got exit code ${failingResult.status}\n` +
      `stdout:\n${failingResult.stdout}\nstderr:\n${failingResult.stderr}`);
    assert(
      output.includes(missingReference) &&
        output.includes(`source contract "${missingSourcePath}" no longer exists`) &&
        output.includes(renamedReference) &&
        output.includes(
          `source contract "${renamedSourcePath}" no longer declares companion "${renamedCompanion}"`
        ) &&
        output.includes('Remove the stale registry key or update it'),
      `multi-stale approved companion failure did not include every registry key, reason, and cleanup guidance:\n${output}`
    );
  } finally {
    rmSync(cloneParent, { recursive: true, force: true });
    rmSync(passingOutputRoot, { recursive: true, force: true });
    rmSync(failingOutputRoot, { recursive: true, force: true });
  }

  assert(!existsSync(cloneParent), 'isolated multi-stale companion clone was not cleaned up');
  assert(!existsSync(passingOutputRoot), 'passing multi-stale catalog build output was not cleaned up');
  assert(!existsSync(failingOutputRoot), 'failing multi-stale catalog build output was not cleaned up');
});

// 11c. Governance guard: every family must declare an explicit display_name
// in its FAMILY.md frontmatter — no family should rely on the auto-titlecase
// fallback in readFamilyDisplayName(), which exists only so a brand-new
// family never blocks a build, not as a permanent substitute for a real name.
test('every family declares an explicit display_name in FAMILY.md (no generated-fallback names)', () => {
  const missing = [];
  for (const f of catalog.families) {
    const familyMdPath = join(REPO_ROOT, f.name, 'FAMILY.md');
    let text;
    try {
      text = readFileSync(familyMdPath, 'utf-8');
    } catch {
      missing.push(`${f.name} (no FAMILY.md found)`);
      continue;
    }
    const fmMatch = text.replace(/\r\n/g, '\n').match(/^---\n([\s\S]*?)\n---/);
    const hasDisplayName = !!fmMatch && /^display_name:\s*\S.*$/m.test(fmMatch[1]);
    if (!hasDisplayName) missing.push(f.name);
  }
  assert(missing.length === 0,
    `${missing.length} famil${missing.length === 1 ? 'y' : 'ies'} missing an explicit display_name in FAMILY.md: ${missing.join(', ')}`);
});

// 12. C1: every family with a non-null narrativeBody actually has prose
// content (not just whitespace or the generated summary marker leaking
// through), so /families/:family never renders an empty page silently.
test('avoid guidance never repeats a Boundaries section', () => {
  assert(extractAvoid('## Boundaries\n\n- Never publish.\n').length === 0, 'Boundaries leaked into avoid');
  assert(extractAvoid('## When Not to Use\n\n- Drafting.\n').join() === 'Drafting.', 'When Not to Use was not read');
});

test('extracted bullets keep their wrapped lines and skip nested ones', () => {
  const items = extractListItems('- first line\n  wraps here\n  - nested\n    more\n- second\n\n  loose text');
  assert(JSON.stringify(items) === JSON.stringify(['first line wraps here', 'second']), `got ${JSON.stringify(items)}`);
});

test('a purpose taken from hand-written FAMILY.md prose is labeled authored', () => {
  const same = (actual, value, source) => assert(actual.value === value && actual.source === source,
    `got ${JSON.stringify(actual)}, expected ${value} (${source})`);
  same(familyPurpose(undefined, 'Written narrative.'), 'Written narrative.', 'authored');
  same(familyPurpose('Written purpose.', 'Written narrative.'), 'Written purpose.', 'authored');
  same(familyPurpose(undefined, null), null, 'generated');
});

test('families with a narrativeBody have real, non-trivial prose', () => {
  for (const f of catalog.families) {
    if (f.narrativeBody !== null) {
      assert(f.narrativeBody.trim().length > 20,
        `family "${f.name}" has a narrativeBody but it is suspiciously short: "${f.narrativeBody}"`);
      assert(!f.narrativeBody.includes('FAMILY_SUMMARY_START'),
        `family "${f.name}" narrativeBody leaked a generated marker`);
    }
  }
});

// 13. Evidence-policy derivation: a `validated`/`published` claim with weak
// or missing evidence must be held back to a lower maturity, with
// maturitySource flagged as 'evidence-policy' so the mismatch is visible.
// This exercises the pure applyEvidencePolicy() helper directly against
// synthetic fixtures, since no current package's frontmatter declares
// `validated`/`published` — it is not a re-assertion against catalog.json.
test('evidence-policy downgrades an unsupported "validated" claim to "usable"', () => {
  const noEvidence = { status: 'not-run', evalCount: 0, benchmarkCount: 0, testCount: 0, scriptCount: 0 };
  const { maturity, downgraded } = applyEvidencePolicy('validated', noEvidence);
  assert(maturity === 'usable', `expected downgrade to "usable", got "${maturity}"`);
  assert(downgraded === true, 'expected downgraded=true for an unsupported "validated" claim');
});

test('evidence-policy downgrades an unsupported "published" claim to "validated"', () => {
  const analyticalOnly = { status: 'analytical', evalCount: 1, benchmarkCount: 0, testCount: 0, scriptCount: 0 };
  const { maturity, downgraded } = applyEvidencePolicy('published', analyticalOnly);
  assert(maturity === 'validated', `expected downgrade to "validated", got "${maturity}"`);
  assert(downgraded === true, 'expected downgraded=true for a "published" claim without live evidence');
});

test('evidence-policy leaves a "validated" claim alone when a real eval/benchmark artifact exists', () => {
  const withEval = { status: 'analytical', evalCount: 2, benchmarkCount: 0, testCount: 0, scriptCount: 0 };
  const { maturity, downgraded } = applyEvidencePolicy('validated', withEval);
  assert(maturity === 'validated', `expected "validated" to stand, got "${maturity}"`);
  assert(downgraded === false, 'expected downgraded=false when an eval artifact backs the claim');
});

// Release 1: a bare test file is structural scaffolding, not evidence that
// a graded case was ever run — it must not be enough to sustain a
// "validated" (or, transitively, "published") claim on its own.
test('a bare test file alone cannot satisfy "validated"', () => {
  const testFileOnly = { status: 'analytical', evalCount: 0, benchmarkCount: 0, testCount: 5, scriptCount: 0 };
  assert(hasSubstantiveEvidenceArtifact(testFileOnly) === false,
    'a test-file-only evidence record should not count as substantive evidence');
  const { maturity, downgraded } = applyEvidencePolicy('validated', testFileOnly);
  assert(maturity === 'usable', `expected a bare test file to downgrade "validated" to "usable", got "${maturity}"`);
  assert(downgraded === true, 'expected downgraded=true when only a test file backs a "validated" claim');
});

test('a bare test file alone cannot satisfy "published"', () => {
  // testCount alone never reaches evidence.status 'live' (live requires a
  // graded benchmark run — see deriveEvidenceV2), so a "published" claim
  // backed only by a test file must fall all the way to "usable", not stop
  // at "validated".
  const testFileOnly = { status: 'analytical', evalCount: 0, benchmarkCount: 0, testCount: 5, scriptCount: 0 };
  const { maturity, downgraded } = applyEvidencePolicy('published', testFileOnly);
  assert(maturity === 'usable', `expected a bare test file to downgrade "published" all the way to "usable", got "${maturity}"`);
  assert(downgraded === true, 'expected downgraded=true when only a test file backs a "published" claim');
});

test('evidence-policy leaves a "published" claim alone when live evidence exists', () => {
  const live = { status: 'live', evalCount: 4, benchmarkCount: 2, testCount: 3, scriptCount: 1 };
  const { maturity, downgraded } = applyEvidencePolicy('published', live);
  assert(maturity === 'published', `expected "published" to stand, got "${maturity}"`);
  assert(downgraded === false, 'expected downgraded=false when live evidence backs the claim');
});

test('evidence-policy never touches maturity at or below "usable"', () => {
  for (const m of ['placeholder', 'skeleton', 'draftable', 'usable']) {
    const { maturity, downgraded } = applyEvidencePolicy(m, { status: 'not-run', evalCount: 0, benchmarkCount: 0, testCount: 0, scriptCount: 0 });
    assert(maturity === m, `expected "${m}" to be untouched, got "${maturity}"`);
    assert(downgraded === false, `expected downgraded=false for "${m}"`);
  }
});

// 14. Cross-check the shipped catalog.json itself: whenever a skill's
// maturitySource is NOT 'evidence-policy', its maturity must actually meet
// the evidence bar unassisted (i.e. the build didn't forget to flag a
// downgrade). This re-runs the same pure policy against real package data.
test('every shipped skill satisfies its own declared maturitySource (evidence-policy re-check)', () => {
  for (const s of catalog.skills) {
    const { maturity: policed, downgraded } = applyEvidencePolicy(s.maturity, s.evidence);
    if (s.maturitySource === 'evidence-policy') {
      // The catalog is already showing the held-back maturity; re-applying
      // the policy to that (already-downgraded) value must be a no-op.
      assert(!downgraded, `skill "${s.name}" is marked evidence-policy but its shipped maturity "${s.maturity}" still fails the policy (would downgrade further to "${policed}")`);
    } else {
      assert(!downgraded, `skill "${s.name}" claims maturity "${s.maturity}" via ${s.maturitySource} but does not meet the evidence-policy bar for it (policy would downgrade to "${policed}") — the build should have set maturitySource to "evidence-policy"`);
    }
  }
});

// ─── Release 0: provenance tests ───────────────────────────────────────────
// These guard against the shallow-checkout regression where every skill's
// createdAt/lastModified/commitSha silently fell back to today's deploy
// commit instead of the file's real git history.

// Only enforced in CI: a Replit dev workspace clone can report itself as
// "shallow" while still carrying a large, useful commit window (see
// ensureFullHistory()'s comment in build-catalog.js), so this would be a
// false positive locally. The production deploy workflow is what must have
// full history, and it sets GITHUB_ACTIONS=true.
const inCI = process.env.GITHUB_ACTIONS === 'true' || process.env.CI === 'true';
test('this checkout has full git history (not shallow) [enforced in CI]', () => {
  if (!inCI) { console.log('    (skipped outside CI)'); return; }
  let isShallow;
  try {
    isShallow = execSync('git rev-parse --is-shallow-repository', {
      cwd: REPO_ROOT, stdio: ['pipe', 'pipe', 'ignore'], encoding: 'utf8',
    }).trim();
  } catch (err) {
    throw new Error(`could not determine checkout depth: ${err.message}`);
  }
  assert(isShallow === 'false', 'checkout is shallow — per-file git history is unavailable, so the catalog cannot carry real provenance');
});

test('every skill has non-null lastModified, commitSha, and createdAt', () => {
  const missing = catalog.skills.filter(s => !s.lastModified || !s.commitSha || !s.createdAt);
  assert(missing.length === 0,
    `${missing.length} skill(s) missing provenance fields (fabricated-fallback regression?): ${missing.slice(0, 5).map(s => s.name).join(', ')}`);
});

// Deterministic fixture check: recompute provenance directly with `git log`
// for a sample of historically distinct skill paths and assert the catalog
// build derived the same values, independent of build-catalog.js's own
// internal helpers (this test does not import or call them).
test('sampled skills\' provenance matches direct `git log` output', () => {
  const sample = catalog.skills.filter(s => s.path).slice(0, 5);
  assert(sample.length >= 1, 'no skills available to sample for provenance cross-check');
  for (const s of sample) {
    const relPath = s.path;
    const absPath = join(REPO_ROOT, relPath);
    if (!existsSync(absPath)) continue; // renamed/removed since catalog build; skip
    const newest = execSync(`git log -n 1 --format="%aI %H" -- ${JSON.stringify(relPath)}`,
      { cwd: REPO_ROOT, encoding: 'utf8', stdio: ['pipe', 'pipe', 'ignore'] }).trim();
    assert(newest, `git log returned no history for "${relPath}" — cannot verify provenance`);
    const [, expectedSha] = newest.split(' ');
    assert(s.commitSha && expectedSha.startsWith(s.commitSha),
      `skill "${s.name}" commitSha "${s.commitSha}" does not match \`git log\` HEAD-for-path "${expectedSha}"`);

    const history = execSync(`git log --follow --format="%aI" -- ${JSON.stringify(relPath)}`,
      { cwd: REPO_ROOT, encoding: 'utf8', stdio: ['pipe', 'pipe', 'ignore'] }).trim().split('\n').filter(Boolean);
    const expectedCreatedAt = history[history.length - 1];
    assert(s.createdAt === expectedCreatedAt,
      `skill "${s.name}" createdAt "${s.createdAt}" does not match oldest \`git log --follow\` entry "${expectedCreatedAt}"`);
  }
});

// At least one long-lived skill's real creation date must predate the
// current HEAD commit's date — the concrete symptom of the shallow-checkout
// bug was every skill showing the *deploy* date as its creation date.
test('at least one skill\'s createdAt predates the current HEAD commit (not a deploy-timestamp fabrication)', () => {
  const headDate = execSync('git log -n 1 --format=%aI', { cwd: REPO_ROOT, encoding: 'utf8' }).trim();
  const older = catalog.skills.find(s => s.createdAt && s.createdAt < headDate);
  assert(older, `no skill has a createdAt earlier than HEAD (${headDate}) — provenance may be fabricated from the deploy commit`);
});

// ─── Release 0: project-summary.json contract ──────────────────────────────

// ─── Release 1: catalog/detail/search-index payload split ─────────────────
// Guards the regression this release fixes: shipping every skill's full
// body text in the same payload every route (Home, Compare, family pages)
// fetches just to support Explore's search box.

test('catalog.json skills no longer carry a bodyText field (payload split)', () => {
  const withBody = catalog.skills.filter(s => Object.prototype.hasOwnProperty.call(s, 'bodyText'));
  assert(withBody.length === 0,
    `${withBody.length} skill(s) still carry catalog.json bodyText — it should live only in search-index.json`);
});

test('search-index.json exists with one entry per catalog skill, each carrying non-empty bodyText', () => {
  const SEARCH_INDEX_PATH = join(GENERATED_PUBLIC_DIR, 'data', 'search-index.json');
  assert(existsSync(SEARCH_INDEX_PATH), `${SEARCH_INDEX_PATH} was not generated`);
  const index = JSON.parse(readFileSync(SEARCH_INDEX_PATH, 'utf-8'));
  assert(Array.isArray(index), 'search-index.json is not an array');
  assert(index.length === catalog.skillCount,
    `search-index.json has ${index.length} entries, expected ${catalog.skillCount}`);
  const byName = new Map(index.map(e => [e.name, e]));
  for (const s of catalog.skills) {
    const entry = byName.get(s.name);
    assert(entry, `search-index.json is missing an entry for "${s.name}"`);
    assert(typeof entry.bodyText === 'string' && entry.bodyText.length > 0,
      `search-index.json entry for "${s.name}" has empty/missing bodyText`);
  }
});

test('every skill has a per-skill detail JSON file with its raw (unstripped) markdown body', () => {
  const sample = catalog.skills.slice(0, 8);
  for (const s of sample) {
    const detailPath = join(GENERATED_PUBLIC_DIR, 'data', 'skills', s.family, `${s.name}.json`);
    assert(existsSync(detailPath), `missing detail file for "${s.name}" at ${detailPath}`);
    const detail = JSON.parse(readFileSync(detailPath, 'utf-8'));
    assert(detail.name === s.name, `detail file for "${s.name}" has mismatched name "${detail.name}"`);
    assert(typeof detail.rawBody === 'string' && detail.rawBody.length > 0,
      `detail file for "${s.name}" has empty/missing rawBody`);
    // rawBody must be real markdown (retains at least one heading marker),
    // not the markdown-stripped plain text used for search.
    assert(/^#{1,6}\s/m.test(detail.rawBody) || detail.rawBody.includes('#'),
      `detail file for "${s.name}" rawBody looks stripped of markdown structure`);
  }
});

test('detail pruning removes obsolete release assets without removing unrelated files', () => {
  const detailRoot = mkdtempSync(join(tmpdir(), 'catalog-detail-prune-test-'));
  const currentFamilyDir = join(detailRoot, 'current-family');
  const removedFamilyDir = join(detailRoot, 'removed-family');
  const unrelatedPath = join(currentFamilyDir, 'README.txt');
  const activePath = join(currentFamilyDir, 'active-skill.json');
  const stalePath = join(currentFamilyDir, 'renamed-away-skill.json');
  const removedFamilyStalePath = join(removedFamilyDir, 'removed-skill.json');

  try {
    mkdirSync(currentFamilyDir, { recursive: true });
    mkdirSync(removedFamilyDir, { recursive: true });
    writeFileSync(unrelatedPath, 'keep this unrelated file');
    writeFileSync(activePath, '{}');
    writeFileSync(stalePath, '{}');
    writeFileSync(removedFamilyStalePath, '{}');

    const removed = pruneSkillDetailFiles(new Set(['current-family/active-skill.json']), detailRoot);
    assert(removed === 2, `expected 2 obsolete detail files to be removed, got ${removed}`);
    assert(existsSync(activePath), 'detail pruning removed an active release asset');
    assert(existsSync(unrelatedPath), 'detail pruning removed an unrelated release file');
    assert(!existsSync(stalePath), 'detail pruning left behind a renamed release asset');
    assert(!existsSync(removedFamilyDir), 'detail pruning left behind an empty removed family directory');
  } finally {
    rmSync(detailRoot, { recursive: true, force: true });
  }
});

// Capability flags: this is the regression test for the exact defect that
// motivated `capabilities.mjs` — `localStackComposer` sitting hardcoded
// `false` in project-summary.json while the composer was actually shipped
// and wired in. Re-derive every flag fresh from the real repo tree (not
// from build-catalog.js's cached run) and fail if it disagrees with what
// shipped in project-summary.json.
test('project-summary.json capabilities match freshly re-derived capabilities.mjs output', () => {
  assert(existsSync(SUMMARY_PATH), `${SUMMARY_PATH} was not generated`);
  const summary = JSON.parse(readFileSync(SUMMARY_PATH, 'utf-8'));
  const fresh = computeCapabilities(FORGE_ROOT);
  for (const capability of CAPABILITIES) {
    assert(
      Object.prototype.hasOwnProperty.call(summary.capabilities, capability.key),
      `project-summary.json capabilities is missing "${capability.key}" (${capability.description})`
    );
    assert(
      summary.capabilities[capability.key] === fresh[capability.key],
      `project-summary.json reports capabilities.${capability.key}=${summary.capabilities[capability.key]}, ` +
        `but the shipped repo tree says it should be ${fresh[capability.key]} (${capability.description})`
    );
  }
  const extraKeys = Object.keys(summary.capabilities).filter(
    (key) => !CAPABILITIES.some((c) => c.key === key)
  );
  assert(extraKeys.length === 0, `project-summary.json has undeclared capability keys not in capabilities.mjs: ${extraKeys.join(', ')}`);
});

test('project-summary.json exists and matches the catalog it was built from', () => {
  assert(existsSync(SUMMARY_PATH), `${SUMMARY_PATH} was not generated`);
  const summary = JSON.parse(readFileSync(SUMMARY_PATH, 'utf-8'));
  assert(summary.skillCount === catalog.skillCount, 'project-summary.json skillCount does not match catalog.json');
  assert(summary.familyCount === catalog.familyCount, 'project-summary.json familyCount does not match catalog.json');
  assert(summary.sourceCommit === catalog.sourceCommit, 'project-summary.json sourceCommit does not match catalog.json');
  assert(typeof summary.capabilities === 'object' && summary.capabilities !== null, 'project-summary.json is missing a capabilities object');
  const maturitySum = Object.values(summary.maturityCounts || {}).reduce((a, b) => a + b, 0);
  assert(maturitySum === summary.skillCount, `project-summary.json maturityCounts sum to ${maturitySum}, expected ${summary.skillCount}`);
});

// ─── Regression: build must hard-fail on a genuinely shallow checkout in CI ──
// The unit-level checks above assert the *current* checkout has full history
// and skip outside CI — they never actually exercise the failure path. This
// test creates a real shallow clone (git clone --depth 1) of the repo and
// runs build-catalog.js against it with GITHUB_ACTIONS=true, proving the
// guard in ensureFullHistory() actually exits non-zero instead of silently
// falling back to fabricated provenance. This is the concrete regression
// this task hardens against: a future edit to ensureFullHistory() (or its
// removal) that stops failing closed would be caught here, not just by a
// check against whatever this environment's checkout already happens to be.
test('build-catalog.js hard-fails in CI against a genuinely shallow checkout (not a silent fallback)', () => {
  const tmpParent = mktempCloneDir();
  try {
    const clonePath = join(tmpParent, 'shallow-clone');
    execSync(`git clone --depth 1 --no-local --quiet file://${WORKSPACE_ROOT} ${JSON.stringify(clonePath)}`, {
      encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'],
    });
    const buildScript = join(clonePath, 'artifacts', 'forge', 'scripts', 'build-catalog.js');
    assert(existsSync(buildScript), `shallow clone is missing ${buildScript} — clone did not succeed as expected`);

    const result = spawnSync(process.execPath, [buildScript], {
      cwd: clonePath,
      env: { ...process.env, GITHUB_ACTIONS: 'true', CI: 'true', ALLOW_SHALLOW_CATALOG_BUILD: '' },
      encoding: 'utf8',
    });
    assert(result.status !== 0,
      `expected build-catalog.js to exit non-zero against a shallow checkout in CI, got exit code ${result.status}\nstdout: ${result.stdout}\nstderr: ${result.stderr}`);
    assert(/shallow/i.test(result.stderr) || /shallow/i.test(result.stdout),
      `build failed as expected, but the failure output does not mention "shallow" — may be failing for an unrelated reason:\nstderr: ${result.stderr}`);

    // The escape hatch documented in ensureFullHistory() must still let a
    // deliberate override proceed (exit 0) with the same shallow checkout,
    // confirming the hard-fail is specifically the CI default, not a
    // permanent block on ever building from a shallow clone.
    const overrideResult = spawnSync(process.execPath, [buildScript], {
      cwd: clonePath,
      env: { ...process.env, GITHUB_ACTIONS: 'true', CI: 'true', ALLOW_SHALLOW_CATALOG_BUILD: '1' },
      encoding: 'utf8',
    });
    assert(overrideResult.status === 0,
      `expected ALLOW_SHALLOW_CATALOG_BUILD=1 to let the build proceed on a shallow checkout, got exit code ${overrideResult.status}\nstderr: ${overrideResult.stderr}`);
  } finally {
    rmSync(tmpParent, { recursive: true, force: true });
  }
});

function mktempCloneDir() {
  return mkdtempSync(join(tmpdir(), 'catalog-shallow-clone-test-'));
}

// Release builds deliberately leave the output and manifest paths at their
// defaults and allow the builder to synchronize the tracked manifest. This
// fixture starts from a clean, local git repository with deliberately stale
// count metadata, then invokes the builder with every validation-only override
// removed. It proves that the release boundary still refreshes the authoritative
// catalog, project summary, and manifest without contacting a live service.
test('release-mode catalog build refreshes manifest counts and shared provenance', () => {
  const fixtureParent = mkdtempSync(join(tmpdir(), 'catalog-release-mode-'));
  const fixtureRoot = join(fixtureParent, 'fixture');
  mkdirSync(fixtureRoot, { recursive: true });

  try {
    const archive = execFileSync('git', ['archive', '--format=tar', 'HEAD'], {
      cwd: WORKSPACE_ROOT,
      maxBuffer: 128 * 1024 * 1024,
    });
    execFileSync('tar', ['-xf', '-', '-C', fixtureRoot], { input: archive });

    execFileSync('git', ['init', '--quiet'], { cwd: fixtureRoot });
    execFileSync('git', ['config', 'user.email', 'catalog-fixture@example.invalid'], { cwd: fixtureRoot });
    execFileSync('git', ['config', 'user.name', 'Catalog Fixture'], { cwd: fixtureRoot });
    execFileSync('git', ['add', '.'], { cwd: fixtureRoot });
    execFileSync('git', ['commit', '--quiet', '-m', 'catalog release fixture'], { cwd: fixtureRoot });
    execFileSync('git', ['branch', '-M', 'main'], { cwd: fixtureRoot });

    const manifestPath = join(fixtureRoot, 'skillz.manifest.json');
    const staleManifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
    staleManifest.distributionSkillCount = 0;
    staleManifest.activeFamilyCount = 0;
    staleManifest.distributionFamilyCount = 0;
    staleManifest.maturityCounts = { stale: 1 };
    staleManifest.evidenceStatusCounts = { stale: 1 };
    staleManifest.countsGeneratedAt = 'stale-fixture-metadata';
    writeFileSync(manifestPath, JSON.stringify(staleManifest, null, 2) + '\n', 'utf8');

    const releaseEnv = { ...process.env, GITHUB_REF_NAME: 'main' };
    for (const variable of [
      'FORGE_PUBLIC_DIR',
      'FORGE_MANIFEST_PATH',
      'FORGE_SKIP_MANIFEST_SYNC',
      'ALLOW_SHALLOW_CATALOG_BUILD',
    ]) {
      delete releaseEnv[variable];
    }

    const buildScript = join(fixtureRoot, 'artifacts', 'forge', 'scripts', 'build-catalog.js');
    const result = spawnSync(process.execPath, [buildScript], {
      cwd: fixtureRoot,
      env: releaseEnv,
      encoding: 'utf8',
    });
    const output = `${result.stdout || ''}\n${result.stderr || ''}`;
    assert(result.status === 0,
      `release-mode catalog build failed with exit code ${result.status}\n${output}`);

    const catalog = JSON.parse(readFileSync(
      join(fixtureRoot, 'artifacts', 'forge', 'public', 'data', 'catalog.json'),
      'utf8',
    ));
    const summary = JSON.parse(readFileSync(
      join(fixtureRoot, 'artifacts', 'forge', 'public', 'data', 'project-summary.json'),
      'utf8',
    ));
    const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
    const expectedCommit = execFileSync('git', ['rev-parse', '--short', 'HEAD'], {
      cwd: fixtureRoot,
      encoding: 'utf8',
    }).trim();
    const countBy = (items, key) => items.reduce((counts, item) => {
      counts[item[key]] = (counts[item[key]] || 0) + 1;
      return counts;
    }, {});
    const expectedMaturityCounts = countBy(catalog.skills, 'maturity');
    const expectedEvidenceStatusCounts = countBy(catalog.skills, 'evidenceStatus');

    assert(catalog.skillCount > 0, 'release-mode fixture produced an empty catalog');
    assert(catalog.sourceRepository === manifest.repository,
      'catalog sourceRepository does not match manifest repository');
    assert(catalog.sourceCommit === expectedCommit,
      `catalog sourceCommit=${catalog.sourceCommit} does not match fixture HEAD=${expectedCommit}`);
    assert(catalog.sourceRef === 'main', `catalog sourceRef=${catalog.sourceRef} is not the release ref`);
    assert(summary.generatedAt === catalog.generatedAt,
      'project-summary.json generatedAt does not match catalog.json');
    assert(summary.sourceRepository === catalog.sourceRepository &&
      summary.sourceRef === catalog.sourceRef &&
      summary.sourceCommit === catalog.sourceCommit,
    'project-summary.json provenance does not match catalog.json');
    assert(summary.skillCount === catalog.skillCount &&
      summary.familyCount === catalog.familyCount,
    'project-summary.json counts do not match catalog.json');
    assert(JSON.stringify(summary.maturityCounts) === JSON.stringify(manifest.maturityCounts) &&
      JSON.stringify(summary.evidenceStatusCounts) === JSON.stringify(manifest.evidenceStatusCounts),
    'project-summary.json count maps do not match the synchronized manifest');
    assert(manifest.distributionSkillCount === catalog.skillCount,
      'release-mode manifest distributionSkillCount was not refreshed from catalog.json');
    assert(manifest.activeFamilyCount === catalog.familyCount &&
      manifest.distributionFamilyCount === catalog.familyCount,
    'release-mode manifest family counts were not refreshed from catalog.json');
    assert(JSON.stringify(manifest.maturityCounts) === JSON.stringify(expectedMaturityCounts),
      'release-mode manifest maturityCounts do not match catalog.json');
    assert(JSON.stringify(manifest.evidenceStatusCounts) === JSON.stringify(expectedEvidenceStatusCounts),
      'release-mode manifest evidenceStatusCounts do not match catalog.json');
    assert(manifest.countsGeneratedAt === catalog.generatedAt,
      'release-mode manifest countsGeneratedAt does not identify this catalog build');
    assert(manifest.countsGeneratedFrom ===
      'artifacts/forge/scripts/build-catalog.js (do not hand-edit these count fields)',
    'release-mode manifest countsGeneratedFrom does not identify the authoritative builder');
  } finally {
    rmSync(fixtureParent, { recursive: true, force: true });
  }
});

// The integrity runner invokes this file after building into a temporary
// directory. Skip this outer regression in that child process so the test
// cannot recurse back into the runner it is currently exercising.
const isCatalogIntegrityChild = process.env.CATALOG_INTEGRITY_RUNNER_CHILD === '1';

test('local catalog integrity leaves release metadata unchanged and cleans temporary output', () => {
  if (isCatalogIntegrityChild) return;

  const runnerPath = join(REPO_ROOT, '.agents', 'skills', 'catalog-integrity', 'run.mjs');
  const releasePaths = [
    join(FORGE_ROOT, 'public', 'data', 'catalog.json'),
    join(FORGE_ROOT, 'public', 'data', 'project-summary.json'),
    join(REPO_ROOT, 'skillz.manifest.json'),
  ];
  const before = new Map(releasePaths.map((filePath) => [filePath, readFileSync(filePath)]));
  const temporaryRootNames = () => new Set(
    readdirSync(tmpdir(), { withFileTypes: true })
      .filter((entry) => entry.isDirectory() && entry.name.startsWith('catalog-integrity-'))
      .map((entry) => entry.name),
  );
  const beforeTemporaryRoots = temporaryRootNames();

  const runIntegrity = (env = {}) => spawnSync(process.execPath, [runnerPath], {
    cwd: REPO_ROOT,
    env: {
      ...process.env,
      ...env,
      CATALOG_INTEGRITY_RUNNER_CHILD: '1',
      CATALOG_INTEGRITY_RUNNER_SMOKE: '1',
    },
    encoding: 'utf8',
  });
  const assertReleaseSnapshotUnchanged = (label) => {
    for (const [filePath, previous] of before) {
      assert(
        readFileSync(filePath).equals(previous),
        `${label} changed release file ${filePath}`,
      );
    }
  };
  const assertTemporaryRootsClean = (label) => {
    const leakedRoots = [...temporaryRootNames()]
      .filter((name) => !beforeTemporaryRoots.has(name));
    assert(
      leakedRoots.length === 0,
      `${label} left temporary catalog output behind: ${leakedRoots.join(', ')}`,
    );
  };

  const passingRun = runIntegrity();
  assert(
    passingRun.status === 0,
    `catalog integrity runner should pass:\nstdout:\n${passingRun.stdout}\nstderr:\n${passingRun.stderr}`,
  );
  assertReleaseSnapshotUnchanged('Successful catalog integrity run');
  assertTemporaryRootsClean('Successful catalog integrity run');

  const failingRun = runIntegrity({ CATALOG_INTEGRITY_FORCE_TEST_FAILURE: '1' });
  assert(
    failingRun.status !== 0,
    `catalog integrity runner should fail when validation fails:\nstdout:\n${failingRun.stdout}\nstderr:\n${failingRun.stderr}`,
  );
  assertReleaseSnapshotUnchanged('Failed catalog integrity run');
  assertTemporaryRootsClean('Failed catalog integrity run');
});

test('local catalog integrity reports cleanup failures separately from validation', () => {
  if (isCatalogIntegrityChild) return;

  const runnerPath = join(REPO_ROOT, '.agents', 'skills', 'catalog-integrity', 'run.mjs');
  const reportRoot = mkdtempSync(join(tmpdir(), 'catalog-integrity-report-'));
  const temporaryRootNames = () => new Set(
    readdirSync(tmpdir(), { withFileTypes: true })
      .filter((entry) => entry.isDirectory() && entry.name.startsWith('catalog-integrity-'))
      .map((entry) => entry.name),
  );
  const beforeTemporaryRoots = temporaryRootNames();
  const assertTemporaryRootsClean = (label) => {
    const leakedRoots = [...temporaryRootNames()]
      .filter((name) => !beforeTemporaryRoots.has(name));
    assert(
      leakedRoots.length === 0,
      `${label} left temporary catalog output behind: ${leakedRoots.join(', ')}`,
    );
  };

  try {
    const runScenario = ({ name, expectedExit, expectedValidationStatus }) => {
      const reportPath = join(reportRoot, `${name}.json`);
      const summaryPath = join(reportRoot, `${name}-summary.md`);
      const env = {
        ...process.env,
        CATALOG_INTEGRITY_RUNNER_CHILD: '1',
        CATALOG_INTEGRITY_RUNNER_SMOKE: '1',
        CATALOG_INTEGRITY_REMOVE_OUTPUT_BEFORE_CLEANUP: '1',
        GITHUB_STEP_SUMMARY: summaryPath,
      };
      delete env.CATALOG_INTEGRITY_FORCE_TEST_FAILURE;
      if (expectedValidationStatus === 'failed') env.CATALOG_INTEGRITY_FORCE_TEST_FAILURE = '1';

      const result = spawnSync(process.execPath, [runnerPath, '--json', reportPath], {
        cwd: REPO_ROOT,
        env,
        encoding: 'utf8',
      });
      assert(
        result.status === expectedExit,
        `${name} validation should preserve exit ${expectedExit} despite cleanup failure:\n` +
          `stdout:\n${result.stdout}\nstderr:\n${result.stderr}`,
      );
      assert(
        result.stderr.includes('catalog integrity: cleanup failed') && result.stderr.includes('ENOENT'),
        `console output should identify the real rmSync failure separately:\n${result.stderr}`,
      );
      const summary = readFileSync(summaryPath, 'utf8');
      assert(summary.includes(`Build/test validation: **${expectedValidationStatus.toUpperCase()}**`),
        `GitHub summary should preserve the build/test validation result:\n${summary}`);
      assert(summary.includes(
        'Temporary output cleanup: **FAILED** (operational; does not change the validation result)',
      ), `GitHub summary should identify cleanup as operational and separate:\n${summary}`);
      assert(summary.includes('Cleanup diagnostic:') && summary.includes('ENOENT'),
        `GitHub summary should include the filesystem diagnostic:\n${summary}`);
      if (expectedValidationStatus === 'failed') {
        assert(
          result.stderr.includes('controlled catalog validation failure fixture'),
          `console output should retain the validation failure separately:\n${result.stderr}`,
        );
      }

      const report = JSON.parse(readFileSync(reportPath, 'utf8'));
      assert(report.status === expectedValidationStatus,
        `JSON should preserve ${name} validation status separately from cleanup`);
      assert(report.cleanup?.status === 'failed', 'JSON report should identify cleanup as failed');
      assert(
        report.cleanup?.error.includes('ENOENT'),
        `JSON report should preserve the real filesystem error: ${JSON.stringify(report.cleanup)}`,
      );
      const cleanupCheck = report.checks.find(
        ({ name: checkName }) => checkName === 'temporary validation output cleanup',
      );
      assert(cleanupCheck?.status === 'failed', 'JSON checks should report cleanup failure distinctly');
      assert(
        cleanupCheck?.severity === 'operational',
        'cleanup failure should not be classified as catalog validation failure',
      );
      assert(
        report.checks.find(({ name: checkName }) => checkName === 'catalog build')?.status === 'passed' &&
          report.checks.find(({ name: checkName }) => checkName === 'catalog test')?.status === expectedValidationStatus,
        'JSON report should preserve the original build and test results separately from cleanup',
      );
      assertTemporaryRootsClean(`Real filesystem cleanup failure fixture (${name})`);
    };

    runScenario({ name: 'successful-validation', expectedExit: 0, expectedValidationStatus: 'passed' });
    runScenario({ name: 'failed-validation', expectedExit: 1, expectedValidationStatus: 'failed' });
  } finally {
    rmSync(reportRoot, { recursive: true, force: true });
  }
});

console.log(`\n${passed} passed, ${failed} failed`);
if (failed > 0) {
  console.error('\nFAILED TESTS:');
  for (const f of failures) console.error(`  - ${f.name}: ${f.message}`);
  process.exit(1);
}
