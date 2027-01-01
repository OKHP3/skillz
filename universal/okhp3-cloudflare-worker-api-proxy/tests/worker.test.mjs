// Runs the Worker exactly as SKILL.md prints it. No network and no real keys.
// node --test universal/okhp3-cloudflare-worker-api-proxy/tests/worker.test.mjs
import assert from 'node:assert/strict';
import { timingSafeEqual } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { afterEach, test } from 'node:test';

// Workers have this method. Node doesn't.
crypto.subtle.timingSafeEqual ??= (a, b) => timingSafeEqual(Buffer.from(a), Buffer.from(b));

const skill = readFileSync(new URL('../SKILL.md', import.meta.url), 'utf8').replaceAll('\r\n', '\n');
const blocks = [...skill.matchAll(/```javascript\n([\s\S]*?)```/g)].map((match) => match[1]);
const source = blocks.find((block) => block.includes('export default'));
const variant = blocks.find((block) => !block.includes('export default'));
const load = async (code) =>
  (await import(`data:text/javascript,${encodeURIComponent(code)}`)).default;
const worker = await load(source);

const SITE = 'https://app.example';
const CODE = 'synthetic-access-code-0001';
const base = {
  API_SECRET_KEY: 'synthetic-key',
  UPSTREAM_API_URL: 'https://api.example/v1',
  ALLOWED_ORIGIN: SITE,
};
const privateApp = { ...base, ACCESS_CODE: CODE };
const publicApp = { ...base, TURNSTILE_SECRET_KEY: 'synthetic-turnstile' };

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

async function call(env, { headers = {}, body = '{"input":"hello"}', method = 'POST', turnstile, upstream, using = worker } = {}) {
  const calls = [];
  globalThis.fetch = async (url, init) => {
    if (String(url).includes('/turnstile/')) {
      if (turnstile instanceof Error) throw turnstile;
      return Response.json(turnstile ?? { success: false });
    }
    calls.push({ url, headers: init.headers, body: JSON.parse(init.body) });
    return upstream ?? Response.json({ answer: 'ok' });
  };
  const request = new Request('https://proxy.example/', {
    method,
    headers: { Origin: SITE, ...headers },
    body: method === 'POST' ? body : undefined,
  });
  const response = await using.fetch(request, env);
  return { status: response.status, response, calls };
}

test('a caller without proof never reaches the API', async () => {
  for (const env of [privateApp, publicApp]) {
    for (const headers of [{}, { 'X-Access-Code': '' }, { 'X-Access-Code': 'wrong' }, { 'X-Turnstile-Token': 'forged' }]) {
      const { status, calls } = await call(env, { headers });
      assert.equal(status, 401);
      assert.equal(calls.length, 0);
    }
  }
});

test('the access code lets a caller in and is not passed on', async () => {
  const { status, calls, response } = await call(privateApp, { headers: { 'X-Access-Code': CODE } });
  assert.equal(status, 200);
  assert.deepEqual(await response.json(), { answer: 'ok' });
  assert.equal(calls[0].headers.Authorization, 'Bearer synthetic-key');
  assert.ok(!JSON.stringify(calls).includes(CODE));
});

test('the API success status is kept', async () => {
  const headers = { 'X-Access-Code': CODE };
  for (const upstream of [Response.json({ id: 1 }, { status: 201 }), new Response(null, { status: 204 })]) {
    const { status } = await call(privateApp, { headers, upstream });
    assert.equal(status, upstream.status);
  }
});

test('Turnstile must pass, for this site', async () => {
  const headers = { 'X-Turnstile-Token': 'token' };
  const check = async (turnstile) => (await call(publicApp, { headers, turnstile })).status;
  assert.equal(await check({ success: true, hostname: 'app.example' }), 200);
  assert.equal(await check({ success: true, hostname: 'other.example' }), 401);
  assert.equal(await check({ success: false, hostname: 'app.example' }), 401);
  assert.equal(await check(new Error('offline')), 401);
});

test('another website is refused even with the code', async () => {
  const { status, calls } = await call(privateApp, { headers: { Origin: 'https://other.example', 'X-Access-Code': CODE } });
  assert.equal(status, 403);
  assert.equal(calls.length, 0);
});

test('an unfinished setup refuses every call', async () => {
  const unfinished = [
    base,
    { ...privateApp, ALLOWED_ORIGIN: '*' },
    { ...privateApp, ALLOWED_ORIGIN: undefined },
    { ...privateApp, API_SECRET_KEY: undefined },
    { ...base, ACCESS_CODE: 'short' },
  ];
  for (const env of unfinished) {
    const { status, calls } = await call(env, { headers: { 'X-Access-Code': env.ACCESS_CODE ?? '' } });
    assert.equal(status, 500);
    assert.equal(calls.length, 0);
  }
});

test('bad requests stop before the API', async () => {
  const headers = { 'X-Access-Code': CODE };
  const status = async (options) => {
    const result = await call(privateApp, { headers, ...options });
    assert.equal(result.calls.length, 0);
    return result.status;
  };
  assert.equal(await status({ body: 'not json' }), 400);
  assert.equal(await status({ body: 'null' }), 400);
  assert.equal(await status({ body: '{"messages":[]}' }), 400);
  assert.equal(await status({ body: JSON.stringify({ input: 'x'.repeat(4001) }) }), 400);
  assert.equal(await status({ body: JSON.stringify({ input: 'x'.repeat(20001) }) }), 413);
  assert.equal(await status({ method: 'GET' }), 405);
  assert.equal(await status({ method: 'OPTIONS' }), 204);
});

test('API error details stay on the server', async () => {
  const upstream = new Response('{"error":"private detail"}', { status: 401 });
  const { status, response } = await call(privateApp, { headers: { 'X-Access-Code': CODE }, upstream });
  assert.equal(status, 502);
  assert.ok(!(await response.text()).includes('private detail'));
});

test('the Anthropic variant ignores settings sent by the browser', async () => {
  const start = source.indexOf('function buildUpstreamRequest');
  const end = source.indexOf('async function digest');
  const using = await load(source.slice(0, start) + variant + source.slice(end));
  const { status, calls } = await call({ ...privateApp, MODEL_ID: 'chosen-model' }, {
    using,
    headers: { 'X-Access-Code': CODE },
    body: JSON.stringify({ input: 'hello', model: 'costly-model', max_tokens: 999999, system: 'anything' }),
  });
  assert.equal(status, 200);
  assert.equal(calls[0].headers['x-api-key'], 'synthetic-key');
  assert.equal(calls[0].body.model, 'chosen-model');
  assert.equal(calls[0].body.max_tokens, 1000);
  assert.deepEqual(calls[0].body.messages, [{ role: 'user', content: 'hello' }]);
});
