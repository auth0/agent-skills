---
name: mfa
description: Use when adding MFA or step-up authentication to a Next.js app built with @auth0/nextjs-auth0 — redirect step-up, server-side MfaRequiredError handling, the auth0.mfa API, and popup step-up.
---

# @auth0/nextjs-auth0 — MFA

**Minimum version:** 4.15.0 (MFA + MFA APIs) · 4.19.0 (popup step-up, `mfa.challengeWithPopup`).

Read `node_modules/@auth0/nextjs-auth0/skills/mfa/SKILL.md` (and `node_modules/@auth0/nextjs-auth0/guides/mfa.md`) from the installed package first. If they are absent (older installed version), read the same paths at the matching GitHub release tag of auth0/nextjs-auth0. The package root also ships `skills/SKILL.md`.

## If the package guidance is unavailable

- Create the client with `Auth0Client` from `@auth0/nextjs-auth0/server`.
- v4 has no `handleLogin` export. Step up by redirecting to `/auth/login?acr_values=…&max_age=0&returnTo=…`, or call `auth0.startInteractiveLogin({ authorizationParameters: { acr_values, max_age: 0 }, returnTo })`.
- `amr` is dropped from the session by default: copy it in with a `beforeSessionSaved` hook, then gate on `session.user.amr` server-side.
- Server-side, `getAccessToken({ refresh: true })` throws `MfaRequiredError` (from `@auth0/nextjs-auth0/server` or `/errors`); hand `mfa_token` to the MFA page as described under Gotchas.
- The `auth0.mfa.*` methods are `getAuthenticators({ mfaToken })`, `enroll({ mfaToken, authenticatorTypes, oobChannels?, phoneNumber?, email? })`, `challenge({ mfaToken, challengeType: 'oob', authenticatorId })` and `verify(...)`. **Exception to the usual "always challenge" rule, following this SDK's own guidance:** challenge only out-of-band factors (SMS, voice, email, push), since that is what delivers the code; verify an OTP factor directly with `verify({ mfaToken, otp })`. A just-enrolled factor verifies with its enrollment response.
- `mfa.challengeWithPopup()` from `@auth0/nextjs-auth0/client` must run from a direct user-gesture handler (a button `onClick`), never an async `catch`.

## Gotchas

- `mfa_token` is a bearer credential: never put it in a URL or query string, never log it. Keep it in a short-lived httpOnly, Secure cookie, re-check the session `sub` when reading it back, and delete it after a successful verify.
- Never persist `barcodeUri`, the OTP `secret` or recovery codes; return them once in the response.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
