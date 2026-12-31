import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { deriveEvidence, deriveEvidenceV2 } from './build-catalog.js';

// A benchmark with graded runs and an executor used to read as live even when
// it declared itself historical.
const root = mkdtempSync(join(tmpdir(), 'forge-evidence-'));
function derive(metadata, version = '1.0.0') {
  mkdirSync(join(root, 'benchmarks'), { recursive: true });
  writeFileSync(join(root, 'benchmarks', 'benchmark.json'), JSON.stringify({
    metadata: { skill_version: '1.0.0', executor_model: 'fixture', timestamp: '2026-01-01T00:00:00Z', ...metadata },
    runs: [{ eval_id: 1 }],
  }));
  const file = join(root, 'SKILL.md');
  const v2 = deriveEvidenceV2(file, version);
  return { v1: deriveEvidence(file, version).evidenceStatus, v2: v2.status, blockers: v2.blockers };
}

try {
  for (const metadata of [{}, { evaluation_status: 'live' }, { evaluation_status: 'live-synthetic' }]) {
    assert.deepEqual(derive(metadata), { v1: 'live', v2: 'live', blockers: [] });
  }
  for (const [status, expected] of [['historical', 'historical'], ['analytical', 'analytical'], ['not-run', 'not-run']]) {
    const result = derive({ evaluation_status: status });
    assert.deepEqual([result.v1, result.v2], [expected, expected], `declared ${status}`);
    assert.equal(result.blockers.length, 1, `declared ${status} must block release`);
  }
  assert.doesNotMatch(derive({ evaluation_status: 'historical' }).blockers[0], /evaluates version/);
  assert.match(derive({}, '1.1.0').blockers[0], /evaluates version 1\.0\.0/);
} finally {
  rmSync(root, { recursive: true });
}

// Its benchmark note says that no new live outcome is claimed.
const oracle = fileURLToPath(new URL('../../../lifetrkr/okhp3-daily-oracle/SKILL.md', import.meta.url));
assert.equal(deriveEvidence(oracle, '1.3.0').evidenceStatus, 'historical');
assert.equal(deriveEvidenceV2(oracle, '1.3.0').status, 'historical');
console.log('Evidence status: a declared historical, analytical or not-run benchmark never reads as live.');
