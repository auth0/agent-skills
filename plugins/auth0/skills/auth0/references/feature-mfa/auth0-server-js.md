---
name: mfa
description: Use when adding MFA to a server-side app built with @auth0/auth0-server-js — catching MfaRequiredError and enrolling, challenging and verifying through serverClient.mfa.
---

# @auth0/auth0-server-js — MFA

**Minimum version:** 1.5.0 (Early Access; static domain only, not available in resolver/MCD mode).

The user is already signed in via Universal Login; `getAccessToken` raises `MfaRequiredError` when the resource server signals step-up, and the MFA API is driven through `serverClient.mfa` (present only on static-domain instances).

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

- `listAuthenticators({ mfaToken })` → `Authenticator[]` (`id`, `authenticatorType`: `'otp'`/`'oob'`/`'recovery-code'`, `active`, `oobChannels`).
- `enrollAuthenticator({ mfaToken, authenticatorTypes, oobChannels?, phoneNumber? })` → `OtpEnrollmentResponse` (`barcodeUri`, `secret`, `recoveryCodes?: string[]`) or `OobEnrollmentResponse` (`oobCode`).
- `challengeAuthenticator({ mfaToken, challengeType, authenticatorId })` → `{ oobCode, bindingMethod }`. `challengeType` is `'otp'` for OTP authenticators and `'oob'` for out-of-band. Always challenge an enrolled authenticator before `verify`, OTP included; a just-enrolled factor verifies with its enrollment response.
- `verify(options, storeOptions?)` — `options` includes `mfaToken` plus one of `{ factorType: 'otp', otp, audience? }`, `{ factorType: 'oob', oobCode, bindingCode?, audience? }`, or `{ factorType: 'recovery-code', recoveryCode, audience? }`. Returns `MfaVerifyResponse` (`accessToken`, `idToken?`, `refreshToken?`, `tokenType`, `expiresAt`, `scope?`, `recoveryCode?`).

`verify()` persists tokens to the session store, so `getSession()`/`getUser()` reflect the authenticated state afterward. There is no `amr` accessor; decode it from the ID token if needed.

Errors: `isMfaRequiredError` (guard), `MfaListAuthenticatorsError`, `MfaEnrollmentError`, `MfaChallengeError`, `MfaVerifyError`; each exposes `cause.error` and `cause.error_description`.

## Gotchas

- First-enrollment recovery codes come from `recoveryCodes` on the enroll response, not from `verify()`. `recoveryCode` on a verify response is a replacement code, set only for `factorType: 'recovery-code'`.
- `mfaToken` is a bearer credential: never put it in a URL or query string, never log it. Keep only `mfaToken` (and a `returnTo` target) in a short-lived httpOnly, Secure cookie or server-side session.
- Never persist `barcodeUri`, `secret` or `recoveryCodes` in a cookie, session or store; return them once in the response.
- `barcodeUri` is a plain `otpauth://` string; render it as a QR image locally with a QR library (e.g. `qrcode`, on the server or in the browser) rather than hand-writing an encoder. Never build a third-party QR-service URL (e.g. `api.qrserver.com`) from it, because that sends the OTP secret off-host.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
