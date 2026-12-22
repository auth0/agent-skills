---
name: enterprise-connect
description: Use when adding Enterprise Connect (customer-IdP SSO by email domain) to an Express app built with @auth0/auth0-express — work-email login, callback and federated logout.
---

# @auth0/auth0-express — Enterprise Connect

**Minimum version:** 1.0.0-beta.3 (first stable: 1.0.0)

`createAuth0({ enterpriseConnect: true, onCallback })` mounts the callback and the app builds its own session in `onCallback`. Enterprise Connect exists only in `@auth0/auth0-express`, not in `express-openid-connect`.

## Flow

```ts
import express from 'express';
import { createAuth0, startEnterpriseLogin } from '@auth0/auth0-express';

const app = express();
app.use(express.urlencoded({ extended: false })); // req.body for the email form
// domain, clientId, clientSecret, appBaseUrl, sessionSecret default to AUTH0_DOMAIN, AUTH0_CLIENT_ID,
// AUTH0_CLIENT_SECRET, APP_BASE_URL, AUTH0_SESSION_SECRET (the B2B Integration's credentials)
app.use(createAuth0({
  enterpriseConnect: true,
  async onCallback(req, res, { user, appState }) {
    // create the app's own session from user (sub, email, org_id), marked as enterprise; then end the response
    res.redirect((appState as { returnTo?: string } | undefined)?.returnTo ?? '/dashboard');
  },
}));

app.post('/login/work', async (req, res, next) => {
  try {
    const redirected = await startEnterpriseLogin(req, res, { email: String(req.body.email ?? '').trim(), returnTo: '/dashboard' });
    if (!redirected) res.redirect('/login'); // not federated: the app's existing login
  } catch (err) { next(err); }
});

app.get('/logout', async (req, res, next) => { // enterprise sessions; clear the app session first
  try {
    const url = await req.auth0.client.logout({ returnTo: `${process.env.APP_BASE_URL}/login`, federated: true });
    res.redirect(url.href);
  } catch (err) { next(err); }
});
```

## Gotchas

- `onCallback` is required with `enterpriseConnect: true` and must end the response on every path; otherwise the SDK answers 500 `callback_not_resolved`.
- `requiresAuth()` and `req.auth0.client.getSession()` / `getUser()` throw in this mode; guard with the app's own session.
- The mounted `/auth/logout` is already federated but returns to the app base URL and can't clear the app session. Use a separate route as above, and don't re-register `/auth/logout`.
- `startEnterpriseLogin` stores `returnTo` as-is: pass a fixed same-origin path, never a request parameter.

Tenant setup (the B2B Integration, Local Resource Discovery, organizations and SSO tickets), the shared flow and logout rules, and the protocol values (`login_hint`, `org_id`, `federated`) are SDK-independent and covered by the Auth0 agent skill's Enterprise Connect reference.
