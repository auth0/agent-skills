# @auth0/auth0-express - Personal Agent Protocol (Poppy)

**Minimum version:** `1.1.0-beta.0`, the first Poppy release. Install from the `beta` dist-tag and pin the exact version (`npm i -E @auth0/auth0-express@1.1.0-beta.0`). `latest` (1.0.x) has no Poppy API.

Framework-specific surface only. The shared rules live in the shared Poppy reference.

## Turn Poppy on

`createAuth0({ poppy })` takes `true` (same as `{}`) or `PoppyOptions`, all optional: `config` (parsed `poppy.json`, no file read), `configPath` (`string | URL`, default `'poppy.json'` in `process.cwd()`, read once at startup), `guestStore` (`PoppyGuestStore<StoreOptions>`), `cookie` (`sameSite`, `secure`, `path` of the guest cookie), `agentSessionMaxAge` (seconds, above 30, default `7200`) and `protectedResource` (overrides for the protected-resource document).

```ts
import express from 'express';
import { createAuth0 } from '@auth0/auth0-express';

const app = express();
// Other options come from AUTH0_DOMAIN, AUTH0_CLIENT_ID, AUTH0_CLIENT_SECRET,
// AUTH0_SESSION_SECRET, APP_BASE_URL and AUTH0_AUDIENCE.
app.use(createAuth0({ poppy: { configPath: new URL('./poppy.json', import.meta.url) } }));
```

Mount it at the site root (a sub-path hides the discovery files from agents) and before middleware that sets cookies, such as `express-session`. `mountRoutes: false` also turns the discovery files off; serve them with `req.auth0.client.poppy.getDiscoveryDocument(req.path)`.

## What the mounted routes do

- `/.well-known/poppy.json` and `/.well-known/oauth-protected-resource`: public `200` JSON, answered before any cookie or session handling.
- `/auth/login` (the Application Login URI) reads `iss` and `target_link_uri` and forwards neither. No `iss` is a normal login; a wrong `iss` gets `400` before any cookie is set. `target_link_uri` is the landing page only when `iss` matches and the target is on your site.
- `/auth/callback` makes a guest (its own cookie, never a session) or a signed-in agent (a normal session, `act` names the agent).
- `/auth/logout` also drops the guest, and for a guest or a browser with no session redirects to the tenant's `/v2/logout`.

## Read who is driving the browser

`req.auth0.client.poppy` throws `InvalidConfigurationError` without the option.

- `getVisitor()` returns a `PoppyVisitor`, guest first (keep guest state under `visitor.poppy.key`): `{ kind: 'none' }`, `{ kind: 'anonymous', anonymous }`, `{ kind: 'user', user, poppy? }` or `{ kind: 'guest', poppy }`. `getUser()` never returns a guest.
- `getContext()` returns `{ kind: 'human' }` or a `PoppyAgentContext`: `state` (`'guest'` or `'signed_in'`), `sub`, `act` (`act.sub` is the agent), `scopes` (empty for a guest) and `key`, the opaque Session key.
- `getGuestAccessToken()` returns the guest's `TokenSet`. It is `undefined` when the browser has no guest, the guest has ended, or the token has expired. To renew an expired token, check that `getVisitor()` returns kind `guest` first, and redirect to `/auth/login?prompt=none` only when it is `undefined`. Never do it for other visitors or on every request: the page would loop, and for a visitor with no guest the same link is a normal login that can answer `500`. A signed-in agent uses `getAccessToken()`. Neither has a refresh token.

## Guard routes

`requiresAuth()` never redirects a guest, because a login cannot sign a guest in: it answers `403`. Pass `onGuest(req, res, next)` to answer yourself or call `next()`. The claim checks (`claimEquals()`, `claimIncludes()`, `claimCheck()`) give a guest `401`. None checks scopes, so a signed-in agent passes with the full account: check `getContext()` scopes yourself, or set `web.unscoped` to `true` in the deployed `poppy.json`. To keep agents off a page, require `visitor.kind === 'user' && !visitor.poppy`.

## Errors

Failures reach `next(error)` with `error.status`, a fixed `error.code` and the original on `error.cause`. Compare the code with `PoppyErrorCode` (exported), not `instanceof`.

- `403` on `/auth/callback`: `poppy_sign_in_required` (a guest is in the browser and a person logs in; log out first), `invalid_poppy_guest` or `invalid_poppy_agent` (malformed ID token), `session_expired`.
- `400` on `/auth/login`: `issuer_validation_error` (`iss` empty, repeated or not your issuer).
- `500`, no code: anything else, with a generic message.

## SDK-specific gotchas

- Turn `poppy` on before the first agent join, or that session stays ordinary and passes as a user.
- `audience` must be the identifier of the API the agent's token is for (or the tenant default must be that API), or a signed-in join fails in the callback with `500`.
- `auth.issuer` must be exactly `https://<AUTH0_DOMAIN>/`. `domain` must be a static string; a resolver or `enterpriseConnect` throws `InvalidConfigurationError` at startup.
- The guest cookie `__Host-a0_poppy` needs https and `path: '/'`; for local http set `poppy.cookie.secure` to `false`.
- A custom `guestStore` must key records on a random per-browser id your server sets (each call gets `{ request, response }`), never on `identifier` alone.
- Send `Cache-Control: no-store` on every route but the discovery files.
- Express 4 does not forward a rejected promise: `try`/`catch` async handlers and call `next(error)`.
- Agents skip bad discovery files silently. Call `req.auth0.client.poppy.verifyConfig()` once to list the issues.

Maintained example: [EXAMPLES.md, Personal Agent Protocol (Poppy)](https://github.com/auth0/auth0-express/blob/beta/packages/auth0-express/EXAMPLES.md#personal-agent-protocol-poppy) and [examples/example-express-web-poppy](https://github.com/auth0/auth0-express/tree/beta/examples/example-express-web-poppy).

All calls above are accurate for `@auth0/auth0-express` 1.1.0-beta.0 - do not read the SDK source to re-verify them.
