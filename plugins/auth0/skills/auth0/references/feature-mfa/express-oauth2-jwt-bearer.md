---
name: mfa
description: Use when adding MFA step-up to an Express API built with express-oauth2-jwt-bearer — gating a sensitive route on a scope the tenant issues only after MFA.
---

# express-oauth2-jwt-bearer — MFA

**Minimum version:** 1.0.0 (`requiredScopes` has taken a single string-or-array argument since the first release).

This is a resource server: it does not run MFA. The tenant issues a high-value scope (`transfer:funds`) only after the user completes MFA, and the API rejects tokens without it with the SDK's 403 `insufficient_scope`.

## API-side scope gate

```js
const { auth, requiredScopes } = require('express-oauth2-jwt-bearer');
const checkJwt = auth(); // reads ISSUER_BASE_URL and AUDIENCE from env

app.get('/api/balance', checkJwt, requiredScopes('read:balance'), handler);
app.post('/api/transfers', checkJwt, requiredScopes('write:transfers transfer:funds'), handler);
```

Claims are on `req.auth.payload`.

## Gotchas

- `requiredScopes` takes ONE argument: a space-delimited string or an array. `requiredScopes('write:transfers transfer:funds')` and `requiredScopes(['write:transfers', 'transfer:funds'])` require both. `requiredScopes('write:transfers', 'transfer:funds')` silently drops the second scope and leaves the step-up check open.
- Access tokens carry no `amr` by default; gate on the scope, not `amr`.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
