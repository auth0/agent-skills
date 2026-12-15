---
name: mfa
description: Use when adding step-up MFA to an Express app built with express-openid-connect — gating sensitive routes and verifying the returned session.
---

# express-openid-connect — MFA

**Minimum version:** 2.17.0.

Redirect-only: this SDK has no MFA API client, so step-up goes through Universal Login via `res.oidc.login()` (also `req.oidc.login()`).

## Step-up gate

```js
const { requiresAuth } = require('express-openid-connect');

const MFA_ACR = 'http://schemas.openid.net/pape/policies/2007/06/multi-factor';

function requiresMfa(req, res, next) {
  const amr = req.oidc.idTokenClaims?.amr;
  if (Array.isArray(amr) && amr.includes('mfa')) return next();
  return res.oidc.login({
    authorizationParams: { acr_values: MFA_ACR, max_age: 0 },
    returnTo: req.originalUrl,
  });
}

app.post('/transfer', requiresAuth(), requiresMfa, (req, res) => {
  // reached only after MFA; re-check req.oidc.idTokenClaims.amr before moving funds
});
```

## Verify the returned session

`afterCallback` confirms the new session contains MFA evidence before it is accepted. From 3.0.0, `req.oidc` inside `afterCallback` reflects the tokens from the current callback, so read the already-verified claims from `req.oidc.idTokenClaims`:

```js
const config = {
  afterCallback: (req, res, session) => {
    const claims = req.oidc.idTokenClaims;
    // afterCallback fires on every callback; only enforce for step-up transactions
    if (claims?.acr === MFA_ACR) {
      const amr = claims.amr;
      if (!Array.isArray(amr) || !amr.includes('mfa')) {
        const err = new Error('MFA not completed');
        err.status = 401; // without a status the error surfaces as a 500
        throw err;
      }
    }
    return session;
  },
};
```

On 2.x, `req.oidc` inside `afterCallback` still reflects the previous session, and the `session` argument is a plain token object with no `claims` property. Read the claims from the already-verified `session.id_token` payload instead (`JSON.parse(Buffer.from(session.id_token.split('.')[1], 'base64url').toString())`).

## Gotchas

- `login()` returns `Promise<void>` and issues the redirect itself; don't also call `res.redirect`.
- Auth0 returns the browser to `returnTo` via GET, so a POST body cannot be replayed. Store the pending action server-side before calling `res.oidc.login()` and read it back on the GET resume.
- Read `amr` from `req.oidc.idTokenClaims`, not `req.oidc.user`; a custom `identityClaimFilter` can drop it from `user`.
- Throwing from `afterCallback` aborts the callback and the session is not saved, which prevents a bypass where the user finishes login without MFA. Set `err.status` (e.g. 401) or the error surfaces as a 500.
- Frontend checks are UX only; the server-side gate is the enforcement.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
