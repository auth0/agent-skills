---
name: enterprise-connect
description: Use when adding Enterprise Connect (customer-IdP SSO by email domain) to a Node server app built with @auth0/auth0-server-js — work-email login, callback and federated logout.
metadata:
  library_version: 1.18.0
---

# @auth0/auth0-server-js — Enterprise Connect

**Minimum version:** 1.14.0

`ServerClient` with `enterpriseConnect: true` runs the discovery-then-login flow and keeps no Auth0 session. The app creates its own session in the callback. Express shown; the same calls apply to any Node server.

## Flow

```ts
import { ServerClient, CookieTransactionStore } from '@auth0/auth0-server-js';

// StoreOptions / cookieHandler: the app's CookieHandler<StoreOptions> for its framework
const auth0 = new ServerClient<StoreOptions>({
  domain: process.env.AUTH0_DOMAIN!,
  clientId: process.env.AUTH0_CLIENT_ID!,          // the B2B Integration's
  clientSecret: process.env.AUTH0_CLIENT_SECRET!,
  enterpriseConnect: true,                         // no stateStore needed
  authorizationParams: { redirect_uri: `${process.env.APP_BASE_URL}/auth/callback`, scope: 'openid profile email' },
  transactionStore: new CookieTransactionStore({ secret: process.env.AUTH0_SESSION_SECRET! }, cookieHandler), // required
});

// Express 4 does not catch async rejections: forward SDK errors with next(err)
app.post('/login/work', async (req, res, next) => {
  try {
    const url = await auth0.startEnterpriseLogin({ email: String(req.body.email ?? '').trim(), returnTo: '/dashboard' }, { request: req, response: res });
    if (url) return res.redirect(url.href);
    res.redirect('/login'); // null: not federated (or malformed email): the app's existing login
  } catch (err) { next(err); }
});

app.get('/auth/callback', async (req, res, next) => {
  try {
    const { user, appState, sessionExpiresAt } = await auth0.completeInteractiveLogin<{ returnTo?: string }>(
      new URL(req.url, process.env.APP_BASE_URL), { request: req, response: res });
    // create the app's own session from user.sub / user.email / user.org_id and sessionExpiresAt, marked as an enterprise session
    res.redirect(appState?.returnTo ?? '/dashboard');
  } catch (err) { next(err); } // throws MissingTransactionError on any request without a login transaction
});

app.get('/logout', async (req, res, next) => { // enterprise sessions; clear the app session first
  try {
    const logoutUrl = await auth0.logout({ returnTo: `${process.env.APP_BASE_URL}/login`, federated: true }, { request: req, response: res });
    res.redirect(logoutUrl.href);
  } catch (err) { next(err); }
});
```

## Gotchas

- Only `startInteractiveLogin`, `startEnterpriseLogin`, `completeInteractiveLogin`, `logout`, `customTokenExchange`, `handleBackchannelLogout`, `getAuthClient` and the `authClient` getter work in this mode. Everything else throws `EnterpriseConnectNotSupportedError`, including `getSession`, `getUser`, `getAccessToken`, `loginWithCustomTokenExchange` and the `mfa`, `passkey` and `database` getters; guard routes with the app's own session.
- `completeInteractiveLogin` returns `sessionExpiresAt` (the `session_expiry` ceiling) and the SDK never reads it again: keep it in the app session and enforce it on every request. The call throws `SessionExpiredError` when the ceiling is already reached.
- `offline_access` is removed from the scope sent to `/authorize`; the constructor warns when the client-level `authorizationParams.scope` includes it.
- `startEnterpriseLogin` stores `returnTo` as-is: pass a fixed same-origin path, never a request parameter.
- In a `CookieHandler` you write, `maxAge` arrives in **seconds** (the transaction cookie defaults to 3600) but Express's `res.cookie` expects **milliseconds**: pass `maxAge * 1000`. Unconverted, the transaction cookie expires in about 3 seconds and the callback throws `MissingTransactionError`. Its `getCookie` / `getCookies` must also return cookies set earlier in the same request (documented on `CookieHandler` after 1.18.0).
- Mark enterprise sessions in the app session so sign-out knows to call `auth0.logout`. Clearing only the app cookie leaves the enterprise IdP session alive.
- A `DomainResolver` together with `enterpriseConnect` needs 1.18.0 or later.

Tenant setup (the B2B Integration, Local Resource Discovery, organizations and SSO tickets), the shared flow and logout rules, and the protocol values (`login_hint`, `org_id`, `federated`) are SDK-independent and not covered here.
