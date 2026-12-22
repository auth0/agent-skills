---
name: mfa
description: Use when adding MFA step-up to a browser app built with @auth0/auth0-spa-js — popup step-up via Universal Login.
---

# @auth0/auth0-spa-js — MFA (step-up)

**Minimum version:** 2.16.0 (popup step-up with `useRefreshTokens` only) · 2.17.0 (popup step-up with or without `useRefreshTokens`).

This leaf covers browser step-up. For the no-redirect MFA API in a plain JS backend, use `@auth0/auth0-auth-js`.

## Popup step-up

This SDK does not trigger step-up with `acr_values`/`max_age`. Set `interactiveErrorHandler: 'popup'` and `getTokenSilently` opens a Universal Login popup automatically, resolving the token once MFA completes.

```js
import { createAuth0Client } from '@auth0/auth0-spa-js';

const auth0 = await createAuth0Client({
  domain: 'YOUR_DOMAIN',
  clientId: 'YOUR_CLIENT_ID',
  interactiveErrorHandler: 'popup', // the only required addition for step-up
  useMrrt: true, // optional: multi-resource refresh tokens
  authorizationParams: { redirect_uri: 'YOUR_CALLBACK_URL' },
});
```

Request the API `audience` plus the high-value `scope`, and proceed only after the call resolves:

```js
import { PopupCancelledError, PopupOpenError, PopupTimeoutError } from '@auth0/auth0-spa-js';

async function transferFunds() {
  try {
    await auth0.getTokenSilently({ authorizationParams: { audience: 'https://api.example.com', scope: 'transfer:funds' } });
  } catch (err) {
    if (err instanceof PopupCancelledError || err instanceof PopupOpenError || err instanceof PopupTimeoutError) return; // abort
    throw err;
  }
  await doTransfer(); // only after step-up succeeded
}
```

Don't check `amr` in the browser; the API enforces the scope server-side.

## Gotchas

- Without `interactiveErrorHandler`, MFA errors throw to the caller: `MfaRequiredError` (carrying `mfa_token`) on the refresh-token path, or a `login_required` error on the default iframe path.
- `PopupOpenError` = blocked, `PopupCancelledError` = user closed, `PopupTimeoutError` = timed out.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
