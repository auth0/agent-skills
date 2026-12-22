---
name: passkeys
description: Use when adding passkey sign-up/sign-in to a backend built with @auth0/auth0-auth-js — issuing the passkey challenge and exchanging the credential for tokens.
metadata:
  library_version: 1.19.0
---

# @auth0/auth0-auth-js — Passkeys

**Minimum version:** 1.12.1 (the `passkey` client shipped in 1.7.0; client credentials are sent on `register` / `challenge` from 1.12.1).

This is the low-level SDK: no session storage, no browser code. Run it server-side; the browser runs the WebAuthn ceremony and posts the credential back.

```ts
import { AuthClient } from '@auth0/auth0-auth-js';

const authClient = new AuthClient({ domain, clientId, clientSecret }); // getTokenByPasskey throws without client credentials
const { authSession, authnParamsPublicKey } = await authClient.passkey.register({ email }); // login: authClient.passkey.challenge()
// browser: base64url-decode → navigator.credentials.create()/get() → send back the base64url-serialized credential JSON
const tokens = await authClient.passkey.getTokenByPasskey({ authSession, credential });
```

## Gotchas

- `getTokenByPasskey` returns the raw token set and stores nothing. Keep it server-side; never return it in a response or log it.
- `register` / `challenge` accept only `clientSecret` on a confidential client (not private-key JWT or mTLS).
- Identifier verification at sign-up needs 1.17.0+. When `register` returns `verificationRequired`, pass the codes as `verification: { email, phone }` to `getTokenByPasskey`. A wrong code throws `PasskeyGetTokenError` with `isRetryable: true`: ask again for `err.verificationRequired` and retry with the same `credential` and `err.authSession`. Branch on `isRetryable`, not on status or message. When it is `false`, check `isMfaRequiredError` before restarting from `register`.

Tenant passkey setup (custom domain, passkey grant, connection settings, device settings), the shared protocol and the My Account enrollment prerequisites are SDK-independent and not covered here.
