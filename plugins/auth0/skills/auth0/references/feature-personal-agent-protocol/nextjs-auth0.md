# @auth0/nextjs-auth0 - Personal Agent Protocol (Poppy)

**Minimum version:** `4.34.0-beta.0`. Install from the `beta` dist-tag and pin the exact version: `npm i -E @auth0/nextjs-auth0@4.34.0-beta.0`. `latest` (4.33.x) has no Poppy API.

Framework-specific surface only; shared rules live in the shared Poppy reference.

## Turn Poppy on

`Auth0Client` takes `poppy: { config, guestSubjectPrefix? }`. `config` is the imported `poppy.json` object, not a path. The SDK serves it as written and reads only `organization.domain` and `auth.issuer` (as Auth0 publishes it, trailing slash included). `guestSubjectPrefix` defaults to `anon_poppy@`, as Auth0 sends.

```ts
import { Auth0Client } from "@auth0/nextjs-auth0/server";
import poppyConfig from "../poppy.json"; // needs "resolveJsonModule": true

export const auth0 = new Auth0Client({ poppy: { config: poppyConfig } });
```

`auth0.middleware()` serves `/.well-known/poppy.json`, `/.well-known/oauth-protected-resource` and `/auth/poppy-context`; run it from `middleware.ts` (`proxy.ts` on Next.js 16) with a matcher that lets `/.well-known/*` through, for example `"/((?!_next/static|_next/image|favicon.ico).*)"`. A bad `config`, a `domain` resolver function or `enterpriseConnect` throws `InvalidConfigurationError` at startup.

## Read the agent's context

`await auth0.poppy.getContext()` (`req` argument in middleware and the Pages Router) returns `{ kind: "human" }` or `{ kind: "agent", state: "guest" | "signed_in", sub, sub_profile?, act, scopes }`. `sub` is the ID token's own subject: the customer's user ID when signed in, `anon_poppy@...` for a guest. The agent is `act.sub`; `act` also has `poppy_sid`, `poppy_user_id` and any other claim Auth0 sent. `scopes` is `[]` for a guest.

```ts
const ctx = await auth0.poppy.getContext();
if (ctx.kind === "agent" && ctx.state === "guest") {
  const guest = await auth0.getAnonymousSession(); // { id, accessToken, expiresAt } or null
}
```

Client components use `poppy.getContext()` from `@auth0/nextjs-auth0`, which reads `/auth/poppy-context`. There is no hook: `useUser()` is `null` for a guest.

- **Guest:** `getSession()` is `null`. It lives in the anonymous-session cookie for at most 2 hours; `onCallback` and `beforeSessionSaved` are not called. Its access token can expire first: `getAnonymousSession()` is then `null`, though the context still says guest, until `/auth/login?prompt=none&returnTo=/` renews it.
- **Signed in:** a normal `getSession()`, hooks run, agent state in `session.internal.poppy`. A join gives no refresh token, so the session ends with the join.

## Login hand-off and logout

- The join arrives at `routes.login` (default `/auth/login`), the application's Initiate Login URI.
- A join `iss` other than `auth.issuer` or the tenant issuer gets `400`; `target_link_uri` is used only on the app's origin.
- Leave `prompt` and `max_age` out of default `authorizationParameters`. Set its `audience` to the API the customer approved, or a signed-in login fails with `access_denied`.
- A guest join ends any session in the app, a person's or an agent's, and revokes its refresh token.
- While a guest is in the browser, only an agent join replaces it and a person's login is refused. `/auth/logout` ends the guest, and with no session always uses `/v2/logout`.

## Key app data by the agent's Session

The SDK stores nothing and computes no key. Use Session ID plus User ID, with the `agent:` prefix:

```ts
const ctx = await auth0.poppy.getContext();
const key = ctx.kind === "agent"
  ? `agent:${ctx.act.poppy_sid}|${ctx.act.poppy_user_id}`
  : (await auth0.getSession())?.user.sub;
```

Never `poppy_sid` alone: the agent chooses it, so two agents can send the same one. The prefix keeps agent keys apart from customer `sub` values. The key carries from guest to signed in only if both IDs repeat; the guest cookie is deleted at sign-in, so save the guest's key yourself.

This key is not the `poppy.key` of `@auth0/auth0-api-js` and `@auth0/auth0-express-api`. If an API of yours on one of them reads the same data, key agents by the same value instead (the SDK formula, base64url of SHA-256 of Session ID, a newline and User ID):

```ts
async function poppyKey(sid: string, userId: string): Promise<string> {
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${sid}\n${userId}`));
  return btoa(String.fromCharCode(...new Uint8Array(hash))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
```

Next.js has no SDK key, so this helper copies the formula of the other SDKs. Keep it in one place, and check that the website key and the API `poppy.key` still match whenever you upgrade either SDK: a later beta may add the agent to the key.

## Errors

`PoppyError` and `PoppyErrorCode` are in `@auth0/nextjs-auth0/errors`; check `error.code`.

- `invalid_poppy_guest`, `invalid_poppy_agent`: a malformed guest or agent login, not stored.
- `poppy_guest_not_supported`: a guest login by popup, passkey or passwordless.
- `poppy_sign_in_required`: a login over an active guest that is not an agent join.
- `session_expired` (`AccessTokenError`, on the callback): the join's tokens were about to expire on arrival.
- Callback errors reach `onCallback`, whose default answers `500`; passkey and passwordless routes answer `403` JSON.
- Client `poppy.getContext()` throws `poppy_not_enabled` or `poppy_context_unavailable`.

## SDK-specific gotchas

- Discovery paths answer `GET` only; other methods fall through.
- `{ kind: "human" }` with no session does not prove no agent: a guest cookie lives in a browser the agent controls.
- Set `web.unscoped: true` in `poppy.json` unless you check `ctx.scopes` before each action. To get API scopes there, add them to `authorizationParameters.scope`; Auth0 grants only the ones the customer approved for the agent.

Maintained example (`beta` branch): [Poppy guide](https://github.com/auth0/nextjs-auth0/blob/beta/guides/poppy.md) and [with-poppy-discovery](https://github.com/auth0/nextjs-auth0/tree/beta/examples/with-poppy-discovery).

All calls above are accurate for `@auth0/nextjs-auth0` 4.34.0-beta.0 - do not read the SDK source to re-verify them.
