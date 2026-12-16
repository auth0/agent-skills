---
name: passkeys
description: Use when adding passkey sign-up/sign-in to an app built with @auth0/auth0-spa-js — in-app passkey buttons via the client's passkey API, or hosted Universal Login passkeys.
---

# @auth0/auth0-spa-js — Passkeys

**Minimum version:** 2.21.0 (`getSignupChallenge` / `getLoginChallenge` / `getTokenWithPasskey`: 2.24.0; `continueSignup`: 2.29.0).

With Universal Login passkeys enabled on the connection, the existing `loginWithRedirect` needs no change. For passkey sign-up/sign-in inside the app's own UI, use `auth0.passkey.signup` / `auth0.passkey.login`.

```ts
import { createAuth0Client } from '@auth0/auth0-spa-js';

const auth0 = await createAuth0Client({
  domain: 'YOUR_CUSTOM_DOMAIN',
  clientId: 'YOUR_CLIENT_ID',
  useRefreshTokens: true,
  authorizationParams: { redirect_uri: window.location.origin },
});

await auth0.passkey.signup({ email });   // or: await auth0.passkey.login();
const user = await auth0.getUser();      // tokens are cached; getTokenSilently() works as usual
```

## Gotchas

- `useRefreshTokens: true` is required (plus Refresh Token Rotation). Without it a later `getTokenSilently()` fails with `login_required` or returns another session's user.
- Pass the database connection as `realm`, not `connection`.
- To own the WebAuthn call, use `passkey.getSignupChallenge` / `getLoginChallenge` / `getTokenWithPasskey` (2.24.0+), all under `auth0.passkey`.
- With identifier verification enabled on the connection, `signup()` throws `PasskeyVerificationRequiredError`. Call `passkey.continueSignup({ email: code })` (2.29.0+).

Tenant passkey setup (custom domain, passkey grant, connection settings, device settings), the shared protocol and the My Account enrollment prerequisites are SDK-independent and covered by the Auth0 agent skill's passkeys reference.
