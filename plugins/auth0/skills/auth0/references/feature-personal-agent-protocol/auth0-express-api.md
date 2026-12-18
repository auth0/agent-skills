# @auth0/auth0-express-api - Personal Agent Protocol (Poppy)

**Minimum version:** `1.1.0-beta.0`, the first Poppy beta. Install from the `beta` dist-tag, pinned: `npm i -E @auth0/auth0-express-api@1.1.0-beta.0`. `latest` (1.0.x) has no Poppy API.

Framework-specific surface only; shared rules live in the shared Poppy reference.

## Turn Poppy on

```ts
import { createAuth0Api } from '@auth0/auth0-express-api';

app.use(
  createAuth0Api({
    domain: process.env.AUTH0_DOMAIN!,
    audience: process.env.AUTH0_AUDIENCE!,
    poppy: {
      verifySession: true,
      publicOrigin: process.env.API_PUBLIC_ORIGIN!, // https origin, no path
      agents: ['https://agent.example/agent.json'],
    },
  })
);
```

- `publicOrigin` is required: missing or invalid throws `InvalidConfigurationError`.
- `verifySession` defaults to `false` (`true` if `agents` is set). Set it `true`, or a route without `requireSession` ignores `Poppy-Session`.
- `agents` (client metadata URLs) defaults to none: any public https agent is accepted, so set it. It filters header Sessions only; for `source: 'token'` check `poppy.agent.id`.

## Protect a route

```ts
import { requiresAuth } from '@auth0/auth0-express-api';

app.get('/cart', requiresAuth({ poppy: { requireSession: true } }), (req, res) => {
  res.json({ key: req.auth0.poppy!.key });
});
```

- `requireSession`: no verified Session gives 400 `invalid_session`. A Session alone passes only without `scopes` and `requireAccount`.
- Account route: `requiresAuth({ scopes: 'orders:write', poppy: { requireSession: true, requireAccount: true } })`. `requireAccount` (boolean only) refuses guest tokens and a Session alone.
- `req.auth0.poppy`: `key`, `sessionId`, `userId`, `agent` (`id`, `poppyAgentId?`), `state` (`signed_in`/`signed_out`), `source` (`header`/`token`). `req.auth0.user` needs a token.

## Errors and HTTP answers

Sent by `requiresAuth()`; the route does not run. Do not handle them.

- No credentials: 401 with `Bearer` and `DPoP` challenges. A Session alone on a `scopes` or `requireAccount` route: 401 (challenges name the `scopes`).
- Bad token: 401 `invalid_token`. Missing scope: 403 `insufficient_scope`. Bad DPoP proof or other `Authorization` scheme: 400.
- JSON body, 400: `invalid_session` (no `WWW-Authenticate`), `session_ended`, `version_unsupported`. 503 `temporarily_unavailable` with `Retry-After`.
- Anything else: `next(error)` (status 500, `The request could not be verified.`). Log `error.cause`, never send it.

To end a Session from your own code, call `next(new SessionEndedError())` and register an error handler after your routes: `const r = toHttpErrorResponse(error)`. If `r` is `undefined`, call `next(error)`. Otherwise call `res.status(r.status).set(r.headers)`, then send `r.body` as JSON, or call `res.end()` when there is no body. Without the handler, Express answers 400 with an HTML page.

## Session store

Optional (default none). Without one the SDK cannot refuse an ended Session. None is built in: extend `PoppySessionStore`, set `poppy.sessionStore`.

- `get(key)` resolves a `PoppySessionRecord` or `undefined`/`null`. `set(key, record)` inserts only if absent (atomic) and resolves to what is stored.
- Record: `{ userId, poppyAgentId?, ended? }`. A truthy `ended` gives 400 `session_ended`.
- `poppy.key` is opaque (Session ID plus User ID): key data by it, never `sessionId`. May change in a later beta.

## Test helper

`@auth0/auth0-express-api/testing` re-exports `createTestAgent` and its types (tests only).

```ts
import { createTestAgent } from '@auth0/auth0-express-api/testing';

const agent = await createTestAgent(); // poppy: { ..., agentMetadata: { fetch: agent.fetch } }
const jwt = await agent.createSessionJwt({ aud: 'https://your-tenant.auth0.com/', htm: 'GET', htu: 'https://api.example.com/cart' });
```

Send the JWT as `Poppy-Session` with `Poppy-Version: 1.0`. Create agent and router together per test. Signed-in tests also pass `accessToken` and mock tenant discovery and JWKS.

## SDK-specific gotchas

- `htu` is checked against `publicOrigin` plus the `req.originalUrl` path (mount path included), never `Host` or `X-Forwarded-*`. A gateway stripping a path prefix breaks every Session.
- The Session `aud` is `https://<domain>/`: use your custom domain if `poppy.json` selects it.
- Only `requiresAuth()` routes are checked. `scopesInclude()` reads only `req.auth0.user`, so put agent scopes in `requiresAuth({ scopes })`.
- A `Poppy-Session` request needs `Poppy-Version` (default `1.0`). `poppy` also changes error answers of existing routes.
- `userId` is not an account: use `req.auth0.user.sub` only when `state` is `'signed_in'`. A guest token (`sub` starts `anon_poppy@`) passes `scopes`: use `requireAccount`.
- No replay store or rate limit: a copied header works for `iatWindow`. Express 4 does not forward a throw from async code: call `next(error)`.

Maintained example: https://github.com/auth0/auth0-express/blob/beta/packages/auth0-express-api/EXAMPLES.md#personal-agents-poppy and https://github.com/auth0/auth0-express/tree/beta/examples/example-express-api-poppy

All calls above are accurate for `@auth0/auth0-express-api` 1.1.0-beta.0 - do not read the SDK source to re-verify them.
