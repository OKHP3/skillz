#!/usr/bin/env node
/**
 * Keep the Dispatch Desk skills' shared references identical to their
 * canonical pages in dispatch-desk/docs/.
 *
 *   node scripts/sync-dispatch-contract.mjs           check, exit 1 on drift
 *   node scripts/sync-dispatch-contract.mjs --write   copy canonical to skills
 */
import { copyFileSync, existsSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const SHARED = {
  'hub-contract.md': ['dispatch-capture', 'dispatch-route', 'dispatch-claim', 'dispatch-handoff', 'dispatch-review'],
  'dispatch-card.md': ['dispatch-route', 'dispatch-claim', 'dispatch-handoff'],
};

// Compare text, so a checkout with CRLF line endings is not reported as drift.
const digest = (file) =>
  createHash('sha256').update(readFileSync(file, 'utf8').replace(/\r\n/g, '\n')).digest('hex');

export function findDrift(root) {
  const family = join(root, 'dispatch-desk');
  const drift = [];
  for (const [name, skills] of Object.entries(SHARED)) {
    const source = join(family, 'docs', name);
    const want = digest(source);
    for (const skill of skills) {
      const copy = join(family, skill, 'references', name);
      if (!existsSync(copy)) drift.push({ source, copy, reason: 'missing' });
      else if (digest(copy) !== want) drift.push({ source, copy, reason: 'differs' });
    }
  }
  return drift;
}

function main(argv) {
  const unknown = argv.filter((arg) => arg !== '--write');
  if (unknown.length) {
    console.error(`Unknown argument: ${unknown.join(' ')}\nUsage: node scripts/sync-dispatch-contract.mjs [--write]`);
    return 2;
  }
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
  const drift = findDrift(root);
  if (!drift.length) {
    console.log('Dispatch Desk shared references match.');
    return 0;
  }
  const write = argv.includes('--write');
  for (const { source, copy, reason } of drift) {
    if (write) copyFileSync(source, copy);
    console.log(`${write ? 'updated' : reason}: ${relative(root, copy)}`);
  }
  return write ? 0 : 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  process.exitCode = main(process.argv.slice(2));
}
