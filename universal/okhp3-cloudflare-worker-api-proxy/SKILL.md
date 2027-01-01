---
name: okhp3-cloudflare-worker-api-proxy
description: >
  Create a Cloudflare Worker that proxies API calls from a static frontend to
  a keyed API, keeping the API key server-side. Use when a client-only app
  (GitHub Pages, Netlify, Cloudflare Pages) needs to call an API that requires
  an API key — and exposing that key in the JavaScript bundle is unacceptable.
  Covers Worker code, caller checks, CORS headers, secret storage, and the
  client-side fetch pattern. Verify current Cloudflare pricing, quotas, and product behavior from
  official documentation before presenting them as guarantees.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: "1.2.1"
  category: universal
  origin: kierans-lifetrkr
  published-to: okhp3/skillz
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Keeping API keys server-side while proxying authorized static-frontend requests through a Cloudflare Worker."
  out_of_scope: "Client-side secret exposure, unrestricted proxying, credential rotation, or unrelated backend design."
compatibility: >
  Cloudflare account and a static frontend on any host.
  No Node.js or local tooling required — deploy via Cloudflare dashboard.

---

# okhp3-cloudflare-worker-api-proxy

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

A Cloudflare Worker is a serverless function that runs at Cloudflare's edge.
It handles the API call server-side, holds the API key in secrets, and returns
the result to your browser. The key never appears in your JavaScript bundle.

## Scope

| In scope | Out of scope |
|---|---|
| A narrow static-frontend-to-keyed-API proxy, a check on who may call it, CORS policy, secret binding, request validation, and client fetch example | Hiding a public endpoint, replacing authentication or authorization, rate-abuse prevention by assumption, or promising current plan limits without verification |

## When to use this

Use this pattern when:
- Your static site needs to call an API that requires a key (Anthropic, OpenAI, SendGrid, etc.)
- Exposing the key in client JavaScript would be a security risk or ToS violation
- You don't want to set up a full backend server

## Decide who may call it first

The Worker's address is public, and the Worker adds your key to every request it
accepts. Pick one check before you deploy:

| Your app | Check | What it stops |
|---|---|---|
| Private: you, or a few people you know | `ACCESS_CODE`, a long random code each person types into the app | Anyone without the code |
| Public: any visitor may use it | `TURNSTILE_SECRET_KEY`, a [Cloudflare Turnstile](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/) check on every call | Simple scripts. Any visitor can still use the proxy, by design |

Use real sign-in instead when people need separate accounts or limits. The Worker
below refuses every call until one check is set up.

## The Worker

```javascript
// worker.js: paste this into the Cloudflare Worker editor

const MAX_BODY_CHARS = 20000;
const MAX_INPUT_CHARS = 4000;

// The only part to adapt. Accept the few fields your app needs, and set
// everything that affects cost here. Return null to reject the request.
function buildUpstreamRequest(body, env) {
  const input = body?.input;
  if (typeof input !== 'string' || !input.trim() || input.length > MAX_INPUT_CHARS) {
    return null;
  }
  return {
    url: env.UPSTREAM_API_URL,
    headers: { Authorization: `Bearer ${env.API_SECRET_KEY}` },
    body: { input },
  };
}

async function digest(text) {
  return crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
}

async function callerIsAllowed(request, env) {
  if (env.ACCESS_CODE) {
    const given = request.headers.get('X-Access-Code') || '';
    return crypto.subtle.timingSafeEqual(await digest(given), await digest(env.ACCESS_CODE));
  }

  const token = request.headers.get('X-Turnstile-Token');
  if (!token || token.length > 2048) return false;
  try {
    const check = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ secret: env.TURNSTILE_SECRET_KEY, response: token }),
    });
    const result = await check.json();
    return result.success === true && result.hostname === new URL(env.ALLOWED_ORIGIN).hostname;
  } catch {
    return false;
  }
}

function isConfigured(env) {
  return Boolean(
    env.API_SECRET_KEY && env.UPSTREAM_API_URL &&
    env.ALLOWED_ORIGIN && env.ALLOWED_ORIGIN !== '*' &&
    (env.ACCESS_CODE ? env.ACCESS_CODE.length >= 20 : env.TURNSTILE_SECRET_KEY)
  );
}

export default {
  async fetch(request, env) {
    if (!isConfigured(env)) return new Response('Proxy is not configured', { status: 500 });

    const headers = {
      'Access-Control-Allow-Origin': env.ALLOWED_ORIGIN,
      'Vary': 'Origin',
    };
    const refuse = (status, message) => Response.json({ error: message }, { status, headers });

    // Turns away other websites. A script can fake this header, so it is not
    // the check that protects the key.
    if (request.headers.get('Origin') !== env.ALLOWED_ORIGIN) return refuse(403, 'Origin not allowed');

    if (request.method === 'OPTIONS') {
      return new Response(null, {
        status: 204,
        headers: {
          ...headers,
          'Access-Control-Allow-Methods': 'POST',
          'Access-Control-Allow-Headers': 'Content-Type, X-Access-Code, X-Turnstile-Token',
          'Access-Control-Max-Age': '86400',
        },
      });
    }
    if (request.method !== 'POST') return refuse(405, 'Method not allowed');

    // This check protects the key. Keep it before anything that costs money.
    if (!(await callerIsAllowed(request, env))) return refuse(401, 'Not allowed');

    let body;
    try {
      const text = await request.text();
      if (text.length > MAX_BODY_CHARS) return refuse(413, 'Request too large');
      body = JSON.parse(text);
    } catch {
      return refuse(400, 'Invalid JSON');
    }
    const call = buildUpstreamRequest(body, env);
    if (!call) return refuse(400, 'Invalid request');

    let upstream;
    try {
      upstream = await fetch(call.url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...call.headers },
        body: JSON.stringify(call.body),
      });
    } catch {
      return refuse(502, 'The API could not be reached');
    }
    if (!upstream.ok) {
      return refuse(upstream.status === 429 ? 429 : 502, 'The API did not accept the request');
    }
    return new Response(upstream.body, {
      status: upstream.status,
      headers: { ...headers, 'Content-Type': 'application/json' },
    });
  },
};
```

## Setup steps (dashboard, no CLI required)

1. **Limit what the key can spend**
   - Create a separate API key for this proxy, and set a spending limit at the API provider where it offers one

2. **Create the Worker**
   - Cloudflare dashboard → Workers & Pages → Create Worker
   - Name it (e.g., `my-api-proxy`)
   - Paste the Worker code above
   - Change `buildUpstreamRequest` to match your API

3. **Add secrets (not visible in code)**
   - Worker → Settings → Variables → Add variable
   - Add as **Secret** (encrypted at rest):
     - `API_SECRET_KEY` = your actual API key
     - `UPSTREAM_API_URL` = the API endpoint you're proxying
     - `ALLOWED_ORIGIN` = your frontend's exact origin, with no path or trailing slash (e.g., `https://username.github.io`)
     - Private app: `ACCESS_CODE` = a random code of at least 20 characters from a password manager
     - Public app: `TURNSTILE_SECRET_KEY` = the secret key of a Turnstile widget made for your frontend's hostname

4. **Deploy, then try to get in**
   - Click Deploy
   - Worker URL: `https://my-api-proxy.your-account.workers.dev`
   - Send your own origin, because the Worker answers `403` without it. Call it once as shown, and once without the last header. Both must return `401`

     ```bash
     curl -i -X POST https://my-api-proxy.your-account.workers.dev \
       -H 'Origin: https://username.github.io' \
       -d '{"input":"test"}' \
       -H 'X-Access-Code: wrong'
     ```

     For a Turnstile app, use `X-Turnstile-Token` in place of `X-Access-Code`

5. **Add the Worker URL to your frontend**
   - Store as an environment variable: `VITE_PROXY_URL=https://my-api-proxy.your-account.workers.dev`
   - In Replit: add to Secrets panel

## Client-side fetch pattern

```typescript
// In your React app. Neither the API key nor the access code is in this code.
const PROXY_URL = import.meta.env.VITE_PROXY_URL;

type Proof = { accessCode: string } | { turnstileToken: string };

async function callApi(input: string, proof: Proof) {
  const header: Record<string, string> = 'accessCode' in proof
    ? { 'X-Access-Code': proof.accessCode }
    : { 'X-Turnstile-Token': proof.turnstileToken };
  const res = await fetch(PROXY_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...header },
    body: JSON.stringify({ input }),
  });
  if (!res.ok) throw new Error(`Proxy error: ${res.status}`);
  return res.json();
}
```

- **Access code:** the person types it. Keep it in memory or `sessionStorage`. Never
  put it in the source, a `VITE_` variable, or a link, because those ship to everyone.
- **Turnstile:** [render the widget](https://developers.cloudflare.com/turnstile/get-started/client-side-rendering/)
  with your site key, which is public. Each token is meant for one use and
  lasts five minutes, so call `turnstile.reset(widgetId)` after every request and wait for the
  new token.

## Anthropic-specific variant

Set `UPSTREAM_API_URL` to `https://api.anthropic.com/v1/messages`, add a `MODEL_ID`
variable, and replace `buildUpstreamRequest`:

```javascript
function buildUpstreamRequest(body, env) {
  const input = body?.input;
  if (typeof input !== 'string' || !input.trim() || input.length > MAX_INPUT_CHARS) {
    return null;
  }
  return {
    url: env.UPSTREAM_API_URL,
    headers: { 'x-api-key': env.API_SECRET_KEY, 'anthropic-version': '2023-06-01' },
    body: {
      model: env.MODEL_ID,
      max_tokens: 1000,
      system: 'Describe the one job this app does.',
      messages: [{ role: 'user', content: input }],
    },
  };
}
```

The Worker picks the model, the length limit and the system prompt. If the browser
could send them, a caller could turn your proxy into a general chat service.

## Current Cloudflare limits

Do not hard-code plan limits or a permanence claim in an implementation. Check the current official Workers pricing and limits documentation for the account, plan, runtime, and deployment date, then record the verified limits in the project deployment notes.

## What CORS does and doesn't do

`ALLOWED_ORIGIN` tells browsers which website may read the Worker's replies. It
doesn't decide who may call the Worker. A command-line tool or another server can
send any `Origin` it likes, so CORS and the `Origin` check never protect the key.
`callerIsAllowed` does.

## Security checklist

- [ ] API key stored as a Worker Secret (encrypted), not a plain variable
- [ ] `ACCESS_CODE` or `TURNSTILE_SECRET_KEY` is set, and a call without proof returns `401`
- [ ] No access code or secret key is in the frontend source, its build, or a link
- [ ] `ALLOWED_ORIGIN` set to your specific frontend origin (not `*`)
- [ ] The Worker sets the model, length limit and other cost settings itself
- [ ] The API key is used only here and has a spending limit where the provider offers one
- [ ] Worker URL is in your frontend as an env var, not hardcoded

## What this does NOT protect against

- **A public app's own visitors:** Turnstile makes scripted use harder. It doesn't limit how much one visitor sends
- **A shared access code:** anyone who gets it can use the proxy until you change it
- **Heavy use:** add a [rate limit](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/) for a public app. That binding needs Wrangler, counts per location, and is approximate, so keep the spending limit too

Never let the frontend send a fixed secret for the Worker to check. Everyone who
opens the page can read it.

## Replacing a Worker built from version 1.1.0 or earlier

Those versions added the key to any request, whatever `ALLOWED_ORIGIN` said. Deploy
this version, update the frontend, then replace the API key and check its past usage.

## Output contract

Return the Worker source, secret names, the check on callers, allowed-origin policy, request/response shape, deployment steps, and a verification checklist with the result of a call that has no proof. Never place a real key in source, logs, examples, or client code. Treat the proxy URL as public and state what abuse controls are still missing.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of the [OKHP3/skillz](https://github.com/OKHP3/skillz) Agent Skill library.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
