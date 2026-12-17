---
name: mfa
description: Use when adding MFA or step-up to a React app built with @auth0/auth0-react — popup step-up via Universal Login, or a custom-UI MFA API flow.
---

# @auth0/auth0-react — MFA

**Minimum version:** 2.14.0 (MFA API) · 2.15.0 (popup step-up). The MFA API flow is Early Access; the tenant must be enabled.

Default to popup step-up (Flow 1). Use the MFA API (Flow 2) only when you need a custom enroll/challenge UI.

## Flow 1 — popup step-up (default)

This SDK does not trigger step-up with `acr_values`/`max_age`. Set `interactiveErrorHandler="popup"`. It works with or without `useRefreshTokens` when the installed `@auth0/auth0-spa-js` is 2.17.0 or later (current releases of this SDK depend on it); on spa-js 2.16 the popup fires only with `useRefreshTokens`. `getAccessTokenSilently` then opens a Universal Login popup automatically on `mfa_required` and resolves the token once MFA completes.

```tsx
import { Auth0Provider } from '@auth0/auth0-react';

<Auth0Provider
  domain="YOUR_DOMAIN"
  clientId="YOUR_CLIENT_ID"
  authorizationParams={{ redirect_uri: window.location.origin, audience: 'https://api.example.com/' }}
  useRefreshTokens
  interactiveErrorHandler="popup"
>
  <App />
</Auth0Provider>
```

Request the API `audience` plus the high-value `scope`, and proceed only after the call resolves:

```tsx
import { useAuth0, PopupOpenError, PopupCancelledError, PopupTimeoutError } from '@auth0/auth0-react';

const { getAccessTokenSilently } = useAuth0(); // inside a component

async function transferFunds() {
  try {
    await getAccessTokenSilently({ authorizationParams: { audience: 'https://api.example.com/', scope: 'transfer:funds' } });
  } catch (e) {
    if (e instanceof PopupOpenError || e instanceof PopupCancelledError || e instanceof PopupTimeoutError) return; // abort
    throw e;
  }
  await doTransfer(); // only after step-up succeeded
}
```

Only `mfa_required` is intercepted; other token errors propagate. Don't check `amr` in the browser; the API enforces the scope server-side.

## Flow 2 — MFA API (custom UI)

Needs `useRefreshTokens`: only the refresh-token path returns an `mfa_token`. Don't set `interactiveErrorHandler="popup"` here: it intercepts `mfa_required` and opens the popup instead of throwing. `getAccessTokenSilently` throws `MfaRequiredError` (`import { MfaRequiredError } from '@auth0/auth0-react'`) with `mfa_token` and `mfa_requirements` (`.enroll` → set up a factor; `.challenge` → already enrolled). `mfa` comes from `useAuth0()`.

- `mfa.getAuthenticators(mfaToken)` → `Authenticator[]` (`{ id, authenticatorType: 'otp'|'oob'|'recovery-code', oobChannel?, active, name? }`)
- `mfa.getEnrollmentFactors(mfaToken)` → `{ type }[]`
- `mfa.enroll({ mfaToken, factorType: 'otp'|'sms'|'email'|'voice'|'push' })` → OTP: `{ barcodeUri, secret, recoveryCodes? }`; OOB: `{ oobCode }` (`phoneNumber` E.164 for sms/voice, `email` for email)
- `mfa.challenge({ mfaToken, challengeType: 'otp'|'oob', authenticatorId })` → `{ challengeType, oobCode?, bindingMethod? }` (`oobCode` only for `'oob'`); pick the type from the authenticator's `authenticatorType`. Always challenge an enrolled `otp`/`oob` factor before verify; a just-enrolled factor verifies with its enrollment response. A `'recovery-code'` authenticator is never challenged: go straight to `verify({ mfaToken, recoveryCode })`.
- `mfa.verify({ mfaToken, otp })` / `({ mfaToken, oobCode, bindingCode? })` / `({ mfaToken, recoveryCode })` → token data, cached in the SDK. A recovery-code verify may return a new `recovery_code`; show it once.

Errors: `MfaEnrollmentError`, `MfaChallengeError`, `MfaVerifyError` (from `@auth0/auth0-react`).

## Gotchas

- Treat `mfa_token` as a bearer credential: never put it in a URL, never log it, keep it only in memory briefly.
- Show `barcodeUri`, the OTP `secret` and recovery codes once; never persist them.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
