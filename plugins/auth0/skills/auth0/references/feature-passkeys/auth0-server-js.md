---
name: passkeys
description: Use when adding passkey sign-up/sign-in to a server-rendered JavaScript app built with @auth0/auth0-server-js — Universal Login passkeys, or startSignup / startLogin / complete for passkeys in the app's own UI.
metadata:
  library_version: 1.18.0
---

# @auth0/auth0-server-js — Passkeys

**Minimum version:** 1.17.0 (`passkey.startSignup` / `startLogin` / `complete`; the lower-level `register` / `challenge` / `getToken` exist since 1.7.0).

With Universal Login passkeys enabled on the connection, the existing login redirect needs no change. For passkey sign-up/sign-in inside the app's own UI, use `serverClient.passkey`: the server starts the flow, the browser runs the WebAuthn ceremony, and the server completes it and persists the session.

```ts
// POST /passkey/signup/start   (login: serverClient.passkey.startLogin({ realm: 'Username-Password-Authentication' }, storeOptions))
const { authnParamsPublicKey, verificationRequired } = await serverClient.passkey.startSignup(
  { email, realm: 'Username-Password-Authentication' },
  storeOptions,   // the same store options your login routes pass; the start call writes the passkey transaction cookie
);
res.json({ authnParamsPublicKey, verificationRequired });

// browser: base64url-decode challenge / user.id / credential ids → navigator.credentials.create() (login: .get())
//          → POST the base64url-serialized credential

// POST /passkey/complete   (one route finishes both signup and login)
await serverClient.passkey.complete({ credential: req.body.credential }, storeOptions); // session persisted like an interactive login
```

## Gotchas

- Finish a `startSignup` / `startLogin` flow with `complete()` only. `register` / `challenge` / `getToken` are the lower-level set and don't mix with it.
- `challenge` and `user.id` (and credential ids) in `authnParamsPublicKey` are base64url strings. Decode them to `ArrayBuffer`s before `navigator.credentials.*`, or use `PublicKeyCredential.parseCreationOptionsFromJSON()` / `parseRequestOptionsFromJSON()`.
- On a confidential client, the start calls (and `register` / `challenge`) accept only `clientSecret`, not `clientAssertionSigningKey` or mTLS. `complete()` works with any of them.
- Set `scope` / `audience` in server code, never from the request.
- `startSignup` and `complete` take `requestOptions` as the trailing argument. Use its `headers` to forward the end user's IP address as `auth0-forwarded-for`: `{ headers: { 'auth0-forwarded-for': ip } }`.
- One passkey flow is stored per browser: a new `startSignup` / `startLogin` replaces it. `complete()` throws `MissingTransactionError` (Auth0 is not called) when no flow is stored, when it has expired (its lifetime follows Auth0's `timeout`: 60 s, or 15 minutes with identifier verification), or when the credential was created for a different challenge, for example in another tab or from a `challenge` that was not base64url-decoded. Start a new flow.
- `complete()` can throw a `PasskeyGetTokenError` for which `isMfaRequiredError(err)` is `true`: the passkey was accepted, no session is persisted, and the stored flow is cleared. Continue with `serverClient.mfa` and pass `origin: 'login'` to `verify()` (1.18.0+); see the `mfa` skill.
- Identifier verification at sign-up is Early Access. If `verificationRequired` is returned, pass a code for each listed identifier as `verification: { email: code }` to `complete()`. On `PasskeyGetTokenError` with `isRetryable` (a wrong code), collect new codes only for the identifiers in `error.verificationRequired` and call `complete()` again with the same credential. Don't call `startSignup` again: it starts a new flow and sends new codes.

Tenant passkey setup (custom domain, passkey grant, connection settings, device settings), the shared protocol and the My Account enrollment prerequisites are SDK-independent and not covered here.
