---
name: mfa
description: Use when adding MFA to an app built with @auth0/auth0-auth-js — the no-redirect MFA API (enroll, list, challenge, verify, delete).
metadata:
  library_version: 1.19.0
---

# @auth0/auth0-auth-js — MFA

**Minimum version:** 1.8.0 (`mfa.verify`); 1.9.1 for MFA context from `passkey.getTokenByPasskey`; 1.19.0 for chained MFA (`mfa_token` on `MfaVerifyError`) and `oobChannel`.

API-driven, no redirect: the app catches `mfa_required` and drives `authClient.mfa` (no separate instantiation).

## MFA API flow

```ts
import { AuthClient, isMfaRequiredError } from '@auth0/auth0-auth-js';

const authClient = new AuthClient({ domain, clientId, clientSecret });

try {
  const tokens = await authClient.getTokenByPassword({ username, password });
} catch (error) {
  if (isMfaRequiredError(error)) {
    const { mfa_token, mfa_requirements } = error.cause; // .enroll / .challenge
  }
}
```

Token methods (`getTokenByPassword`, `getTokenByRefreshToken`, `exchangeToken`, `passkey.getTokenByPasskey` (1.9.1+)) throw with the MFA context on `.cause`. Methods on `authClient.mfa` all take `mfaToken`:

- `enrollAuthenticator({ authenticatorTypes, mfaToken, oobChannels?, phoneNumber?, email? })` → `EnrollmentResponse`, a discriminated union. Narrow on `authenticatorType` before reading type-specific fields: `'otp'` → `{ secret, barcodeUri, recoveryCodes? }` (`barcodeUri` is the `otpauth://` QR string); `'oob'` (`['oob']` + `oobChannels: ['sms']` + `phoneNumber`, or `oobChannels: ['email']` + optional `email`) → `{ oobChannel, bindingMethod?, ... }`.
- `listAuthenticators({ mfaToken })` → `AuthenticatorResponse[]` (`id`, `authenticatorType: 'otp'|'oob'|'recovery-code'`, `oobChannel?` (1.19.0+; the deprecated `oobChannels` may be an array or a single string), `active`, `name?`).
- `challengeAuthenticator({ challengeType, mfaToken, authenticatorId? })` — `challengeType` is `'otp'` for OTP authenticators and `'oob'` for out-of-band; `'oob'` returns `{ oobCode }`.
- `verify({ mfaToken, factorType, ... })` → `TokenResponse` (`accessToken`, `idToken?`, `refreshToken?`, `expiresAt`, `scope?`, `recoveryCode?`). `factorType` is `'otp'` (pass `otp`), `'oob'` (pass `oobCode`, plus `bindingCode` when `bindingMethod === 'prompt'`) or `'recovery-code'` (pass `recoveryCode`; the replacement is on `tokens.recoveryCode`, show once).
- `deleteAuthenticator({ authenticatorId, mfaToken })`: the `mfaToken` field is sent as-is as the Bearer credential, and the Auth0 API only accepts an access token for `https://{yourDomain}/mfa/` with the `remove:authenticators` scope here (see Gotchas).

`verify` throws `MfaVerifyError` on a bad or expired code. From 1.19.0, if another factor is required, that error passes `isMfaRequiredError(err)` and `err.cause.mfa_token` is the token for the next step (chained MFA).

## Gotchas

- Call `challengeAuthenticator` for an enrolled OOB factor before `verify` (when `mfa_requirements.challenge.length > 0`): it delivers the code and returns `oobCode`. For an enrolled OTP authenticator the challenge is optional: go straight to `verify({ factorType: 'otp', otp })`. A just-enrolled factor needs no separate challenge. A `'recovery-code'` authenticator is never challenged: go straight to `verify({ factorType: 'recovery-code', recoveryCode })`.
- Deleting a factor needs a different token from the rest of the flow. The `mfa_token` from `mfa_required` works for enroll, list, challenge and verify, but `DELETE /mfa/authenticators` rejects it. To delete, sign in with `getTokenByPassword({ username, password, audience: 'https://{yourDomain}/mfa/', scope: 'remove:authenticators' })`, complete MFA with `mfa.verify(...)`, then pass the resulting `accessToken` in the `mfaToken` field of `deleteAuthenticator`. To list and delete with that one token, request `scope: 'read:authenticators remove:authenticators'`; with `remove:authenticators` alone it can delete but not list.
- Never put `mfaToken` in a URL or query string (server logs, history, `Referer`). Use `POST` for every MFA endpoint, including listing factors (design it as `POST /mfa/factors`, not `GET`), or send it as a `Bearer` header. Never log it.
- `mfaToken` is a bearer credential: hold it only briefly in an httpOnly, Secure cookie or server-side session. Never persist `barcodeUri`, the OTP `secret`, or recovery codes; return them once in the response.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and not covered here.
