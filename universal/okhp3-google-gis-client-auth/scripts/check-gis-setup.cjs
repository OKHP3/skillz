#!/usr/bin/env node
/**
 * okhp3-google-gis-client-auth — check-gis-setup.cjs
 * Scans a project for the required GIS setup elements and reports gaps.
 *
 * Usage:
 *   node .agents/skills/okhp3-google-gis-client-auth/scripts/check-gis-setup.cjs
 *   node .agents/skills/okhp3-google-gis-client-auth/scripts/check-gis-setup.cjs --root ./my-app
 *   node .agents/skills/okhp3-google-gis-client-auth/scripts/check-gis-setup.cjs --token-key my_token --expiry-key my_expiry
 *
 * Options:
 *   --root <path>          project root to scan (default: current working directory)
 *   --token-key <name>     token key (default: gal_token)
 *   --expiry-key <name>    expiry key (default: gal_expiry)
 *
 * The token storage check reads text, it does not parse or run the code. It
 * follows names within one file: aliases of localStorage, constants that hold a
 * key, and variables that hold a token. It does not see a token passed through
 * a function parameter, a wrapper or storage library, a computed method name,
 * or Object.assign, and an unquoted // in JSX text or a regular expression can
 * hide the rest of its line. An object of design values in a variable named only
 * tokens is a false alarm; name it designTokens. A pass means no such write was found, not that none exists.
 *
 * No dependencies — uses Node.js built-in fs and path modules.
 * Exit 0 = all required elements found.  Exit 1 = gaps detected.
 */

'use strict';

const fs   = require('fs');
const path = require('path');

const args    = process.argv.slice(2);
const rootIdx = args.indexOf('--root');
const ROOT    = rootIdx !== -1 ? path.resolve(args[rootIdx + 1]) : process.cwd();

function optionValue(name, fallback) {
  const index = args.indexOf(name);
  return index !== -1 && args[index + 1] ? args[index + 1] : fallback;
}

const TOKEN_KEY  = optionValue('--token-key', 'gal_token');
const EXPIRY_KEY = optionValue('--expiry-key', 'gal_expiry');

let passed = 0;
let failed = 0;
let warnings = 0;

function pass(label, detail) {
  console.log(`  ✓  ${label}`);
  if (detail) console.log(`       ${detail}`);
  passed++;
}
function fail(label, fix) {
  console.log(`  ✗  ${label}`);
  if (fix) console.log(`       Fix: ${fix}`);
  failed++;
}
function warn(label, detail) {
  console.log(`  ⚠  ${label}`);
  if (detail) console.log(`       ${detail}`);
  warnings++;
}

function readFile(rel) {
  try { return fs.readFileSync(path.join(ROOT, rel), 'utf8'); }
  catch { return null; }
}

function findFiles(dir, ext, maxDepth = 4) {
  const results = [];
  function walk(d, depth) {
    if (depth > maxDepth) return;
    let entries;
    try { entries = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
    for (const e of entries) {
      if (e.name.startsWith('.') || e.name === 'node_modules' || e.name === 'dist') continue;
      const full = path.join(d, e.name);
      if (e.isDirectory()) walk(full, depth + 1);
      else if (e.name.endsWith(ext)) results.push(full);
    }
  }
  walk(dir, 0);
  return results;
}

function grepIn(content, patterns) {
  return patterns.some(p => content.includes(p));
}

// ── Check 1: index.html has GIS CDN script ──────────────────────────────────
console.log('\n  ── GIS CDN script tag ──────────────────────────────');
const indexHtml = readFile('index.html');
if (!indexHtml) {
  fail('index.html found', 'Create index.html at project root (standard for Vite/CRA apps)');
} else {
  const hasGIS = grepIn(indexHtml, [
    'accounts.google.com/gsi/client',
    'gsi/client',
  ]);
  if (hasGIS) {
    pass('GIS CDN script found in index.html');
  } else {
    fail(
      'GIS CDN script NOT found in index.html',
      'Add: <script src="https://accounts.google.com/gsi/client" async defer></script>'
    );
  }

  const hasRedirectUri = grepIn(indexHtml, ['redirect_uri', 'redirectUri', 'callback']);
  if (hasRedirectUri) {
    warn('index.html may reference redirect URIs', 'The GIS token model does NOT use redirect URIs — check this is not a leftover from auth code flow');
  }
}

// ── Check 2: GOOGLE_CLIENT_ID defined somewhere ─────────────────────────────
console.log('\n  ── Client ID configuration ─────────────────────────');
const allSrcFiles = ['.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs']
  .flatMap(ext => findFiles(path.join(ROOT, 'src'), ext));

let foundClientId = false;
for (const f of allSrcFiles) {
  const content = fs.readFileSync(f, 'utf8');
  if (grepIn(content, ['GOOGLE_CLIENT_ID', 'VITE_GOOGLE_CLIENT_ID'])) {
    pass('GOOGLE_CLIENT_ID referenced', `Found in ${path.relative(ROOT, f)}`);
    foundClientId = true;
    break;
  }
}
if (!foundClientId) {
  fail(
    'GOOGLE_CLIENT_ID not found in src/',
    'Add: export const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || \'\';'
  );
}

// ── Check 3: useGoogleAuth hook or initTokenClient usage ────────────────────
console.log('\n  ── GIS token client usage ──────────────────────────');
let foundHook = false;
let hookFile  = '';
for (const f of allSrcFiles) {
  const content = fs.readFileSync(f, 'utf8');
  if (grepIn(content, ['initTokenClient', 'useGoogleAuth'])) {
    foundHook = true;
    hookFile  = path.relative(ROOT, f);
    break;
  }
}
if (foundHook) {
  pass('GIS token client usage found', `Found in ${hookFile}`);
} else {
  fail(
    'No initTokenClient or useGoogleAuth found in src/',
    'Copy the useGoogleAuth hook from the skill\'s references/useGoogleAuth.ts'
  );
}

// ── Check 4: sessionStorage (not localStorage) for token ────────────────────
console.log('\n  ── Token storage safety ────────────────────────────');
// Every pattern below starts at a fixed word or at a name boundary, and open-ended
// parts are bounded, so that minified files and long strings stay fast to scan.
const NAME = '[A-Za-z_$][\\w$]*';
const START = '(?<![\\w$.])';
let callBudget = 10e6; // characters to read in all calls together
const STORE = '(?:(?:window|globalThis|self)\\s*\\??\\.\\s*)?localStorage';

// Comments are dropped and strings are kept, so 'https://x' survives.
// An unclosed string or comment ends with its line or the file.
function stripComments(text) {
  return text.replace(
    /("(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?|`(?:\\[\s\S]|[^`\\])*`?)|\/\/[^\n]*|\/\*[\s\S]*?(?:\*\/|$)/g,
    (_, string) => string || ' ')
    .replace(/\s+/g, space => (space.includes('\n') ? '\n' : ' '));
}

function wordsOf(name) {
  return name.replace(/([a-z0-9])([A-Z])/g, '$1 $2').toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
}

// Words that say the entry is about a token, or is another kind of token.
const ABOUT_A_TOKEN = new Set(['seen', 'shown', 'dismissed', 'enabled', 'has', 'is', 'needs',
  'count', 'length', 'limit', 'budget', 'usage', 'max', 'expiry', 'expires', 'expired',
  'expiration', 'exp', 'type']);
const OTHER_TOKENS = new Set(['design', 'theme', 'color', 'colors', 'style', 'syntax', 'csrf', 'xsrf',
  'prompt', 'completion', 'input', 'output', 'total']);

/** Does a key, variable, or property path name a sign-in token? */
function namesToken(name) {
  const words = wordsOf(name);
  if (words.some(word => ABOUT_A_TOKEN.has(word)) || /token client/.test(words.join(' '))) return false;
  if (/(?:access|id|refresh|bearer) ?tokens?\b/.test(words.join(' '))) return true;
  return words.some(word => /^(?:auth|oauth)?tokens?$/.test(word)) &&
    !words.some(word => OTHER_TOKENS.has(word));
}

/** Return the argument texts of the call whose opening bracket is at `open`. */
function callArguments(text, open) {
  const found = [];
  let depth = 0, start = open + 1, quote = '';
  const end = Math.min(text.length, open + callBudget);
  for (let i = open; i < end; i++) {
    const c = text[i];
    if (quote) {
      if (c === '\\') i++;
      else if (c === quote) quote = '';
    } else if ('"\'`'.includes(c)) quote = c;
    else if ('([{'.includes(c)) depth++;
    else if (')]}'.includes(c)) {
      if (--depth === 0) { found.push(text.slice(start, i).trim()); callBudget -= i - open; return found; }
    } else if (c === ',' && depth === 1) { found.push(text.slice(start, i).trim()); start = i + 1; }
  }
  // Unclosed: judge the part that was read.
  callBudget -= end - open;
  found.push(text.slice(start, end).trim());
  return found;
}

/** Names that hold a string constant, as a variable or an object property. */
function stringConstants(text) {
  const constants = new Map();
  for (const [, name, value] of text.matchAll(new RegExp(`(?<![\\w$])(${NAME})\\s*(?::\\s*string\\s*)?[:=]\\s*['"\`]([^'"\`\\n]*)['"\`]`, 'g'))) {
    if (!constants.has(name)) constants.set(name, []);
    constants.get(name).push(value);
  }
  return constants;
}

function isTokenKey(key, constants) {
  const literal = value => value === TOKEN_KEY || value.endsWith(TOKEN_KEY) || namesToken(value);
  const quoted = key.match(/^(['"`])([\s\S]*)\1$/);
  if (quoted) return literal(quoted[2]);
  const name = (key.match(new RegExp(`(?<![\\w$])(${NAME})[^\\w$]*$`)) || [])[1] || '';
  return (constants.get(name) || []).some(literal) || namesToken(key);
}

/** Does an expression carry a token, rather than a fact about one? */
function carriesToken(value, tokenNames) {
  const code = value
    .replace(/'(?:\\.|[^'\\\n])*'?|"(?:\\.|[^"\\\n])*"?/g, ' ')
    // Comparisons, negations, and conditions yield a fact, not the token.
    .replace(/(?<![\w$.?])[\w$.?]+\s*[!=]==?\s*(?:[\w$.?]+)?/g, ' ')
    .replace(/\bBoolean\([^()]*\)|(?<![\w$)\]])!+\s*[\w$.?]+|(?<![\w$.])[\w$.]+\s*\?(?![.?])/g, ' ');
  const paths = code.match(new RegExp(`${NAME}(?:\\s*\\??\\.\\s*${NAME})*`, 'g')) || [];
  return paths.some(name => namesToken(name) || tokenNames.has(name));
}

/** Variables that are assigned a token somewhere in the same file. */
function tokenVariables(text, constants) {
  const names = new Set();
  // { access_token: t } both reads a token into t and wraps t as a token.
  for (const [, name] of text.matchAll(new RegExp(`access_?token['"]?\\s*:\\s*(${NAME})\\s*[,}=]`, 'gi'))) names.add(name);
  const assigned = new RegExp(`${START}(${NAME})\\s*(?::[^=;(){}\\n]{1,200})?=(?![=>])\\s*([^;\\n]+)`, 'g');
  for (const [, name, value] of text.matchAll(assigned)) {
    const read = value.match(/\bgetItem\s*\(\s*([^()]+)\)/);
    // The result of another call is not assumed to be the token it was given.
    const direct = /^(?:JSON\.stringify|String)\(|^[{`]/.test(value) || !value.includes('(');
    if (read ? isTokenKey(read[1].trim(), constants) : direct && carriesToken(value, names)) names.add(name);
  }
  return names;
}

/** Find localStorage reads and writes that involve the token. */
function localTokenUse(text) {
  const constants = stringConstants(text);
  const tokenNames = tokenVariables(text, constants);
  const stores = new Set([STORE]);
  const setters = new Set();
  const aliases = [
    [stores, `${START}(${NAME})\\s*(?::[^=;\\n]{1,200})?=\\s*${STORE}\\s*(?=[;,)\\n]|$)`],
    [stores, `\\{[^{}]{0,500}\\blocalStorage\\s*:\\s*(${NAME})[^{}]{0,500}\\}\\s*=`],
    [setters, `\\{[^{}]{0,500}\\bsetItem\\s*:\\s*(${NAME})[^{}]{0,500}\\}\\s*=\\s*${STORE}`],
    [setters, `\\{[^{}:]{0,500}\\b(setItem)\\b[^{}]{0,500}\\}\\s*=\\s*${STORE}`],
    [setters, `${START}(${NAME})\\s*=\\s*${STORE}\\s*\\.\\s*setItem\\b(?!\\s*\\()`],
  ];
  for (const [list, pattern] of aliases) {
    for (const [, name] of text.matchAll(new RegExp(pattern, 'g'))) list.add(name.replace(/\$/g, '\\$&'));
  }
  const store = `${START}(?:${[...stores].join('|')})\\s*!?`;
  const method = name => `${store}\\s*(?:\\??\\.\\s*${name}\\b|(?:\\?\\.)?\\s*\\[\\s*['"\`]${name}['"\`]\\s*\\])`;
  const calls = pattern => [...text.matchAll(new RegExp(`(?:${pattern})\\s*(?:\\?\\.\\s*)?\\(`, 'g'))]
    .map(match => callArguments(text, match.index + match[0].length - 1));
  const setter = setters.size ? `|${START}(?:${[...setters].join('|')})` : '';

  const writes = calls(method('setItem') + setter).map(([key = '', value = '']) => [key, value]);
  for (const [, dotted, bracketed, value] of text.matchAll(new RegExp(
    `${store}\\s*(?:\\.\\s*(${NAME})|\\[\\s*([^\\]]{1,200}?)\\s*\\])\\s*=(?!=)\\s*([^;\\n]+)`, 'g'))) {
    writes.push([dotted ? `'${dotted}'` : bracketed, value]);
  }
  return {
    writes: writes.some(([key, value]) => isTokenKey(key, constants) || carriesToken(value, tokenNames)),
    reads: calls(method('getItem')).some(([key = '']) => isTokenKey(key, constants)),
  };
}

let usesSessionStorage = false;
let writesTokenToLocalStorage = false;
let readsTokenFromLocalStorage = false;
for (const f of allSrcFiles) {
  const content = stripComments(fs.readFileSync(f, 'utf8'));
  const local = localTokenUse(content);
  if (local.writes) writesTokenToLocalStorage = true;
  if (local.reads) readsTokenFromLocalStorage = true;
  if (content.includes(TOKEN_KEY) && content.includes('sessionStorage')) {
    usesSessionStorage = true;
  }
}
if (usesSessionStorage && !writesTokenToLocalStorage) {
  pass(`Token key ${TOKEN_KEY} found with sessionStorage (clears on tab close)`);
} else if (writesTokenToLocalStorage || readsTokenFromLocalStorage) {
  fail(
    'Token may be stored in localStorage — use sessionStorage instead',
    'sessionStorage clears on tab close; localStorage persists and is higher risk'
  );
} else {
  warn(`Could not verify token key ${TOKEN_KEY}`, 'Ensure the configured token is stored in sessionStorage, not localStorage');
}

let foundExpiryKey = false;
for (const f of allSrcFiles) {
  if (grepIn(fs.readFileSync(f, 'utf8'), [EXPIRY_KEY])) {
    foundExpiryKey = true;
    break;
  }
}
if (foundExpiryKey) {
  pass(`Expiry key ${EXPIRY_KEY} found`);
} else {
  warn(`Could not verify expiry key ${EXPIRY_KEY}`, 'Store an absolute epoch-millisecond expiry alongside the token');
}

// ── Check 5: .env or Replit Secret for VITE_GOOGLE_CLIENT_ID ────────────────
console.log('\n  ── Environment variable ────────────────────────────');
const envLocal = readFile('.env.local');
const envFile  = readFile('.env');
const hasEnvKey = (envLocal && envLocal.includes('VITE_GOOGLE_CLIENT_ID')) ||
                  (envFile  && envFile.includes('VITE_GOOGLE_CLIENT_ID'));
if (hasEnvKey) {
  pass('VITE_GOOGLE_CLIENT_ID found in .env file');
} else {
  warn(
    'VITE_GOOGLE_CLIENT_ID not found in .env or .env.local',
    'Set via Replit Secret or .env.local: VITE_GOOGLE_CLIENT_ID=YOUR_CLIENT_ID.apps.googleusercontent.com'
  );
}

// ── Summary ──────────────────────────────────────────────────────────────────
console.log('\n  ── Summary ─────────────────────────────────────────');
console.log(`  Passed: ${passed}   Failed: ${failed}   Warnings: ${warnings}`);
if (failed === 0 && warnings === 0) {
  console.log('  ✓ GIS setup looks complete.');
} else if (failed === 0) {
  console.log('  ⚠ Setup complete with warnings — review above.');
} else {
  console.log('  ✗ Setup incomplete — fix the failed checks before testing Google auth.');
}
console.log('');

process.exit(failed === 0 ? 0 : 1);
