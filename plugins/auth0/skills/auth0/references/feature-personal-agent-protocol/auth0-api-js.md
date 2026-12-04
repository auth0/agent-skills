# @auth0/auth0-api-js - Personal Agent Protocol (Poppy)

**Minimum version:** `1.8.0-beta.0`, the first Poppy beta. Install from the `beta` dist-tag and pin the exact version: `npm i -E @auth0/auth0-api-js@1.8.0-beta.0`. `latest` has no Poppy API.

Framework-specific surface only. The shared rules (tenant setup, Session rules, token binding) live in the shared Poppy reference.

## Configure the client

```ts
import { ApiClient } from '@auth0/auth0-api-js';

export const apiClient = new ApiClient({
  domain: process.env.AUTH0_DOMAIN!,
  audience: process.env.AUTH0_AUDIENCE!,
  poppy: {
    publicOrigin: 'https://api.example.com',
    agents: ['https://agent.example/agent.json'],
  },
});
```

No `poppy` field is required, but set `publicOrigin` and `agents` (client metadata URLs). `verifySession` defaults to `false`, or `true` when `agents` is set. `versions` defaults to `['1.0']` (only `1.x`). `iatWindow` defaults to `60` seconds. `agentMetadata.allowPrivateAddresses` (default `false`): development only.

## Verify a request

```ts
const { poppy, claims } = await apiClient.verifyPoppyRequest({
  method: req.method,
  url: req.originalUrl, // a path is fine with publicOrigin; else the full URL
  headers: req.headers, // plain object
  requireSession: true, // literal true: `poppy` is always set
});
```

`poppy` is `{ sessionId, key, userId, version?, agent: { id, poppyAgentId? }, state: 'signed_out' | 'signed_in', source: 'header' | 'token' }`. Key Session state by `poppy.key`, never `sessionId`.

- **Header Session:** the first failing check throws: `Poppy-Version`, `agents`, delegation and signature, `aud` (issuer of `domain`), `htm`, `htu`, `iat`, `ath`, the access token (`verifyAccessToken` rules: `dpop.mode`, a bound token sent as Bearer is refused), token client equals agent (`client_id`, else `azp`), then the store.
- **Signed out or in:** header only is `signed_out` with no `claims`. Header plus an account token is `signed_in`. A guest token (`sub_profile` has `urn:auth0:anonymous_user`, or `sub` starts `anon_poppy@`) is `signed_out` with `claims` set, and its `sub` is no account. Test `poppy.state`, not only `claims`.
- **No header:** `act.poppy_sid` in a verified token gives `source: 'token'`; `agents` does not filter it, so check `poppy.agent.id`. With checks on, a token for an agent in `agents` throws `missing_session`.
- **No credentials:** `{}`, not an error, unless `requireSession` is set (`missing_session`). With checks off (`verifySession` false, no `requireSession`) the header is ignored.

## Errors and HTTP mapping

`toHttpErrorResponse(error)` returns `{ status, headers, body? }` to send as is, or `undefined` for any other error (rethrow, 500).

- `InvalidSessionError` (has `reason`), `SessionEndedError`, `VersionUnsupportedError`: 400, JSON body `invalid_session`, `session_ended`, `version_unsupported`.
- `PoppyUnavailableError` (agent host down or busy): 503, `retry-after`, `temporarily_unavailable`.
- `SignInRequiredError({ scope, dpopMode? })` (you throw it): 401, `www-authenticate` with `scope`, no body. Pass `dpopMode` if `dpop.mode` is not `allowed`. A missing scope is your own 403.
- `VerifyAccessTokenError` 401, `InvalidDpopProofError` and `InvalidRequestError` 400: `www-authenticate`, no body.
- `InvalidConfigurationError` (bad option or `url`) is your mistake: answer 500.

## Session store

Optional (default none). Without one the SDK cannot refuse an ended Session. None is built in: extend the abstract `PoppySessionStore` and pass an instance as `poppy.sessionStore`. `key` is `poppy.key`.

- `get(key)` resolves to a `PoppySessionRecord` (`{ userId, poppyAgentId?, ended? }`), `undefined` or `null`.
- `set(key, record)` inserts only if absent and resolves to the stored record, never overwriting.
- A truthy `ended` makes later requests throw `session_ended`; deleting the record lets the key restart. A throw from `get` or `set` fails the request.

## Test helper

```ts
import { createTestAgent } from '@auth0/auth0-api-js/testing';

const agent = await createTestAgent(); // one per ApiClient
const headers = await agent.createRequestHeaders({
  aud: 'https://example.auth0.com/', htm: 'GET', htu: 'https://api.example.com/cart',
});
```

Build the test `ApiClient` with `poppy: { verifySession: true, agentMetadata: { fetch: agent.fetch } }`, then pass `headers` to `verifyPoppyRequest`. `defect: 'expired_delegation'` and `version: null` make negative tests. A signed-in test needs mocked Auth0 discovery and JWKS.

## SDK-specific gotchas

- Behind a proxy set `publicOrigin` (https, no path); only the path of `url` counts. A mismatch is `invalid_session` (`claim_mismatch`).
- With a custom domain, `domain` must be the custom domain, or every Session fails.
- `headers` must be a plain object (Fetch API: `Object.fromEntries(request.headers)`); a `Headers` or `Map` throws `InvalidConfigurationError`.
- A header Session needs `Poppy-Version`. No `jti` replay store, no rate limit.
- Without `agents`, any https agent URL in the header gets fetched.

Maintained example: [EXAMPLES.md, Personal Agent Protocol (Poppy)](https://github.com/auth0/auth0-auth-js/blob/beta/packages/auth0-api-js/EXAMPLES.md#personal-agent-protocol-poppy).

All calls above are accurate for `@auth0/auth0-api-js` 1.8.0-beta.0 - do not read the SDK source to re-verify them.
