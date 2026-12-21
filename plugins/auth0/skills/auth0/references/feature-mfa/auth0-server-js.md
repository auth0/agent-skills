---
name: mfa
description: Use when adding MFA to a server-side app built with @auth0/auth0-server-js — catching an mfa_required error (isMfaRequiredError) and enrolling, challenging and verifying through serverClient.mfa.
metadata:
  library_version: 1.18.0
---

# @auth0/auth0-server-js — MFA

**Minimum version:** 1.5.0 (Early Access). Resolver (multi-tenant) mode and the `origin` / `mergeScopes` options of `verify` need 1.18.0; at 1.17.0 `serverClient.mfa` throws in resolver mode.

The user is already signed in via Universal Login; `getAccessToken` throws a `TokenByRefreshTokenError` whose `cause` is `mfa_required` when Auth0 answers the refresh with it (`MfaRequiredError` is a type only: narrow with `isMfaRequiredError`). The MFA API is driven through `serverClient.mfa`, which works with a static domain and in resolver mode.

## MFA API flow

```ts
import { ServerClient, isMfaRequiredError } from '@auth0/auth0-server-js';
const serverClient = new ServerClient({ domain, clientId, clientSecret, transactionStore, stateStore });

try {
  const tokenSet = await serverClient.getAccessToken(storeOptions);
} catch (err) {
  if (isMfaRequiredError(err)) {
    const mfaToken = err.cause.mfa_token;
  }
}
```

Methods on `serverClient.mfa`:

- `listAuthenticators({ mfaToken }, requestOptions?, storeOptions?)` → `Authenticator[]` (`id`, `authenticatorType`: `'otp'`/`'oob'`/`'recovery-code'`, `active`, `oobChannel`; `oobChannels` is deprecated).
- `enrollAuthenticator({ mfaToken, authenticatorTypes, oobChannels?, phoneNumber?, email? }, requestOptions?, storeOptions?)` → `OtpEnrollmentResponse` (`barcodeUri`, `secret`, `recoveryCodes?: string[]`) or `OobEnrollmentResponse` (`oobCode`, `barcodeUri?`, `recoveryCodes?`). Email enrollment is `authenticatorTypes: ['oob']` with `oobChannels: ['email']` and an optional `email`.
- `challengeAuthenticator({ mfaToken, challengeType, authenticatorId? }, requestOptions?, storeOptions?)` → `{ challengeType, oobCode?, bindingMethod? }`. `challengeType` is `'otp'` for OTP authenticators and `'oob'` for out-of-band. OTP needs no challenge: call `verify` directly with the user's code (the Auth0 API docs say the challenge request can be skipped for OTP). Challenge an enrolled OOB authenticator before `verify`; a just-enrolled factor verifies with its enrollment response.
- `verify(options, storeOptions?, requestOptions?, loginOptions?)` — `options` includes `mfaToken` plus one of `{ factorType: 'otp', otp, audience? }`, `{ factorType: 'oob', oobCode, bindingCode?, audience? }`, or `{ factorType: 'recovery-code', recoveryCode, audience? }`, and (1.18.0+) `origin?`, `scope?`, `mergeScopes?`. Returns `MfaVerifyResponse` (`accessToken`, `idToken?`, `refreshToken?`, `tokenType`, `expiresAt`, `scope?`, `recoveryCode?`).

`verify()` persists tokens to the session store, so `getSession()`/`getUser()` reflect the authenticated state afterward. There is no `amr` accessor; decode it from the ID token if needed.

**`origin` (1.18.0+)** tells `verify()` what Auth0 answered with `mfa_required`; the MFA token is sealed, so the SDK can't tell. Pass `'login'` after a login method (`completePasswordless`, `completePasswordlessMagicLink`, `passkey.getToken`, `passkey.complete`, `loginWithCustomTokenExchange`) and `'refresh'` after a `getAccessToken` step-up. Omitted, it behaves as `'refresh'`: a login completed that way, for a user who still has a session, keeps the old identity. After a step-up pass `'refresh'` explicitly (without it the audience recorded for the session's refresh token isn't carried over), plus the `audience`, `scope` and `mergeScopes` of the `getAccessToken` call that Auth0 answered with `mfa_required`.

**Resolver mode:** pass the request's `storeOptions` to every `mfa` call. The argument order differs: `listAuthenticators`, `enrollAuthenticator` and `challengeAuthenticator` take `requestOptions` second and `storeOptions` third, so a call without request options passes `undefined` — `mfa.listAuthenticators({ mfaToken }, undefined, storeOptions)`. `verify` takes `storeOptions` second. Passing `storeOptions` second to the first three hands it to `requestOptions`.

Errors: `isMfaRequiredError` (guard), `MfaListAuthenticatorsError`, `MfaEnrollmentError`, `MfaChallengeError`, `MfaVerifyError`; each exposes `cause.error` and `cause.error_description`.

## Gotchas

- `verify()` can answer with a chained `mfa_required` when another factor is needed: it throws an `MfaVerifyError` for which `isMfaRequiredError(err)` is `true`, and `err.cause.mfa_token` is the token for the next step. Replace the stored `mfaToken` with it.
- First-enrollment recovery codes come from `recoveryCodes` on the enroll response, not from `verify()`. `recoveryCode` on a verify response is a replacement code, set only for `factorType: 'recovery-code'`.
- `mfaToken` is a bearer credential: never put it in a URL or query string, never log it. Keep only `mfaToken` (and a `returnTo` target) in a short-lived httpOnly, Secure cookie or server-side session.
- Never persist `barcodeUri`, `secret` or `recoveryCodes` in a cookie, session or store; return them once in the response.
- `barcodeUri` is a plain `otpauth://` string; render it as a QR image locally with a QR library (e.g. `qrcode`, on the server or in the browser) rather than hand-writing an encoder. Never build a third-party QR-service URL (e.g. `api.qrserver.com`) from it, because that sends the OTP secret off-host.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and not covered here.
