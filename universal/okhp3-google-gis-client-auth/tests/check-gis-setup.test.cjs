'use strict';

const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const SCRIPT = path.resolve(__dirname, '..', 'scripts', 'check-gis-setup.cjs');
const HOOK = path.resolve(__dirname, '..', 'references', 'useGoogleAuth.ts');

function check(source, ...args) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'gis-setup-'));
  try {
    fs.mkdirSync(path.join(root, 'src'));
    fs.writeFileSync(path.join(root, 'index.html'),
      '<script src="https://accounts.google.com/gsi/client" async defer></script>');
    fs.writeFileSync(path.join(root, 'src', 'auth.ts'),
      `const id = GOOGLE_CLIENT_ID; initTokenClient(); const expiry = 'gal_expiry';\n${source}\n`);
    return spawnSync(process.execPath, [SCRIPT, '--root', root, ...args], { encoding: 'utf8' });
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
}

for (const source of [
  "localStorage.setItem('gal_token', t);",
  "localStorage.setItem(TOKEN_KEY, t); sessionStorage.setItem('gal_expiry', e); // gal_token",
  "localStorage['gal_token'] = t;",
  "const KEY = 'gal_token'; localStorage.setItem(KEY, t);",
]) {
  test(`rejects a token in localStorage: ${source}`, () => {
    const result = check(source);
    assert.equal(result.status, 1, result.stdout);
    assert.match(result.stdout, /Token may be stored in localStorage/);
  });
}

test('does not call an unrelated sessionStorage use token storage', () => {
  const result = check("sessionStorage.setItem('tab', '1');");
  assert.doesNotMatch(result.stdout, /found with sessionStorage/);
  assert.match(result.stdout, /Could not verify token key/);
});

test('accepts sessionStorage beside unrelated localStorage and legacy cleanup', () => {
  const result = check("sessionStorage.setItem('gal_token', t); localStorage.setItem('theme', 'dark'); localStorage.removeItem('gal_token');");
  assert.equal(result.status, 0, result.stdout);
  assert.match(result.stdout, /gal_token found with sessionStorage/);
});

test('accepts the bundled hook and a custom token key', () => {
  assert.equal(check(fs.readFileSync(HOOK, 'utf8')).status, 0);
  assert.equal(check("sessionStorage.setItem('my.key', t);", '--token-key', 'my.key').status, 0);
  assert.equal(check("localStorage.setItem('my.key', t);", '--token-key', 'my.key').status, 1);
});
