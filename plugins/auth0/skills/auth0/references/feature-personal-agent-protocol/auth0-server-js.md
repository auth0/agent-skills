# @auth0/auth0-server-js - Personal Agent Protocol (Poppy)

**Minimum version:** `1.18.0-beta.0`, the first Poppy beta. Install from the `beta` dist-tag and pin the exact version: `npm i -E @auth0/auth0-server-js@1.18.0-beta.0`. `latest` has no Poppy API.

Framework-specific surface only. The shared rules (tenant setup, discovery, Session rules, verification) live in the shared Poppy reference. Shown with Express.

## Construct the client

```typescript
import { CookieTransactionStore, IssuerValidationError, PoppyError, ServerClient, StatelessPoppyGuestStore, StatelessStateStore } from '@auth0/auth0-server-js';

// Yours: StoreOptions, cookieHandler, secret, appBaseUrl, poppyConfig (parsed poppy.json).
const auth0 = new ServerClient<StoreOptions>({
  domain: process.env.AUTH0_DOMAIN!,
  clientId: process.env.AUTH0_CLIENT_ID!,
  clientSecret: process.env.AUTH0_CLIENT_SECRET!,
  authorizationParams: { redirect_uri: `${appBaseUrl}/auth/callback`, audience: process.env.AUTH0_AUDIENCE },
  transactionStore: new CookieTransactionStore({ secret }, cookieHandler),
  stateStore: new StatelessStateStore({ secret }, cookieHandler),
  poppy: {
    config: poppyConfig, // required, passed as written
    guestStore: new StatelessPoppyGuestStore({ secret }, cookieHandler), // required
    agentSessionMaxAge: 3600, // optional seconds, above 30, default 7200
  },
});
```

The constructor throws `InvalidConfigurationError` for a `domain` resolver, `enterpriseConnect`, or an issuer other than exactly `https://<domain>/`.

## Discovery files

`auth0.poppy.getDiscoveryDocument(pathname)` returns `{ status, headers, body }` for `/.well-known/poppy.json` and `/.well-known/oauth-protected-resource`, else `undefined`. The SDK mounts no routes: GET-route both before any session or cookie middleware. Log `await auth0.poppy.verifyConfig()` at startup: a mismatch makes agents skip the app silently.

## Browser join

```typescript
app.get('/auth/login', async (req, res, next) => {
  try {
    const { returnTo } = auth0.poppy.parseLoginInitiation(new URL(req.originalUrl, appBaseUrl), { appOrigin: appBaseUrl });
    const url = await auth0.startInteractiveLogin({ appState: { returnTo } }, { request: req, response: res });
    res.redirect(url.href);
  } catch (e) {
    if (e instanceof IssuerValidationError) return res.sendStatus(400);
    next(e);
  }
});

app.get('/auth/callback', async (req, res, next) => {
  try {
    const { appState } = await auth0.completeInteractiveLogin<{ returnTo?: string }>(
      new URL(req.originalUrl, appBaseUrl), { request: req, response: res });
    res.redirect(appState?.returnTo ?? '/'); // result.poppy: agent joins only
  } catch (e) {
    // Nothing was stored. PoppyError has a fixed message that is safe to show.
    if (e instanceof PoppyError) return res.status(403).json({ error: e.code, error_description: e.message });
    next(e); // MissingTransactionError, SessionExpiredError, TokenByCodeError: your error page
  }
});
```

`returnTo` is set only if `iss` equals `config.auth.issuer` once and `target_link_uri` is on `appOrigin` (write the scheme). Forward only expected names from its `authorizationParams`, never `prompt`, `audience` or `scope`.

## Guest or signed in

`auth0.poppy.getVisitor(storeOptions)` returns kind `none`, `anonymous`, `user` or `guest`. `guest` and a signed-in agent's `user` carry `poppy`, a `PoppyAgentContext` (`getContext(storeOptions)` returns it, or `{ kind: 'human' }`). `poppy.state` is `'guest'` or `'signed_in'`:

- `guest`: kept in the guest store (`StatelessPoppyGuestStore`, or your own `AbstractPoppyGuestStore` subclass that keys each record on a random id your server sets for the browser, never on `identifier` alone, which is the same for every visitor); `getSession()` and `getUser()` return nothing. Token: `auth0.poppy.getGuestAccessToken(storeOptions)`, never refreshed.
- `signed_in`: a user session with the agent in `user.act`, no refresh token. `getAccessToken()` works until the join token expires. The SDK applies no scopes to your routes: check `poppy.scopes` before each agent action, or set `web.unscoped` to `true` in the deployed `poppy.json`.

Key agent data by `poppy.key`, the same Session key `@auth0/auth0-api-js` gives.

## Hand-off and logout

- A guest join ends any state-store session, a person's too (refresh token revoked, best effort). Every agent login clears the anonymous session (read it first to merge).
- While a guest is present, a person's login throws `poppy_sign_in_required`, so do not send a guest to the login route. To renew an expired guest token, start a silent login from your own route with `startInteractiveLogin({ authorizationParams: { prompt: 'none' } }, storeOptions)`. Do it when the visitor is a guest and `getGuestAccessToken()` is `undefined`, never on every request.
- `auth0.logout({ returnTo }, storeOptions)` drops the guest and sessions and resolves to a `URL` (the tenant's `/v2/logout` for a guest or no session).

## Errors

`PoppyError.code` is `invalid_poppy_guest`, `invalid_poppy_agent`, `poppy_guest_not_supported` or `poppy_sign_in_required`: nothing is stored, answer 403. `completeInteractiveLogin()` also throws `MissingTransactionError` (no login in progress), `SessionExpiredError` (the agent session has ended, so the agent must join again) and `TokenByCodeError` (Auth0 refused the login).

## SDK-specific gotchas

- Turn `poppy` on before setting the Application Login URI, or a guest join becomes an ordinary user session.
- `authorizationParams.audience` must equal the agent token's API identifier exactly, or the callback throws `TokenByCodeError`.
- `cookieHandler.setCookie` must pass `secure` and `path` on: the guest store clears cookies with `maxAge: 0`, and a browser ignores a `__Host-` clear without `Secure`.

Maintained example: [EXAMPLES.md, Personal Agent Protocol (Poppy)](https://github.com/auth0/auth0-auth-js/blob/beta/packages/auth0-server-js/EXAMPLES.md#personal-agent-protocol-poppy).

All calls above are accurate for `@auth0/auth0-server-js` 1.18.0-beta.0 - do not read the SDK source to re-verify them.
