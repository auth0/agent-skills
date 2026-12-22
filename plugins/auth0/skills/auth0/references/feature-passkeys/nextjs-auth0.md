---
name: passkeys
description: Use when adding passkey sign-up/sign-in or passkey enrollment to a Next.js app built with @auth0/nextjs-auth0 — Universal Login passkeys, the in-app auth0.passkey API, and enrolling a passkey for a signed-in user.
---

# @auth0/nextjs-auth0 — Passkeys

**Minimum version:** 4.22.0.

With Universal Login passkeys enabled on the connection, the existing `/auth/login` redirect needs no change. For passkey sign-up/sign-in/enrollment inside the app's own UI, use `auth0.passkey` (server) or `passkey` from `@auth0/nextjs-auth0/client`.

Read `node_modules/@auth0/nextjs-auth0/skills/passkeys/SKILL.md` (4.31.1+) and `node_modules/@auth0/nextjs-auth0/guides/passkeys.md` (4.33.0+) from the installed package first. Older versions don't have them, not even at the matching release tag, so use the section below.

## If the package guidance is unavailable

- Server flow: `auth0.passkey.register({ email })` (sign-in: `auth0.passkey.challenge()`) returns `{ authSession, authnParamsPublicKey }`. The browser decodes the base64url fields (`challenge`, `user.id`, credential ids), runs `navigator.credentials.create()` (sign-in: `.get()`), and `serializeCredential` from `@auth0/nextjs-auth0/client` serializes the result. Back on the server, `auth0.passkey.getToken({ authSession, authResponse })` establishes the session.
- Only `serializeCredential` is exported for the browser step, so decode `authnParamsPublicKey` yourself.
- Enrollment (signed-in user): `auth0.passkey.enrollmentChallenge()`, run the create ceremony, then `enrollmentVerify({ authenticationMethodId, authSession, authResponse })`.
- Client one-call alternative: `passkey.signup({ email })` / `passkey.login()` from `@auth0/nextjs-auth0/client`, which use the routes `auth0.middleware()` mounts. For identifier verification (4.33.0+), pass `onVerificationRequired({ verificationRequired, isRetry })` to `signup()`: return one code per listed identifier (`{ email: code }`). It is called again with `isRetry: true` after a wrong code. Without it, signup fails with `verification_required`.

## Gotchas

- The app must be served from the passkey rpId domain (the custom domain by default) or a subdomain of it; plain `localhost` fails the ceremony.
- The application must be a confidential client; the server token exchange authenticates with the client secret.
- Enrollment needs an MRRT policy on the application for `https://YOUR_CUSTOM_DOMAIN/me/` with `create:me:authentication_methods`.
- Never spread the request body into `register()` / `getToken()`. Pass only validated fields, and set `audience` / `scope` / `connection` / `organization` server-side.
- Identifier verification at sign-up is Early Access (4.33.0+). Server flow: when `register()` returns `verificationRequired`, collect the codes and pass them as `verification: { email, phone }` to `getToken()`.

Tenant passkey setup (custom domain, passkey grant, connection settings, device settings), the shared protocol and the My Account enrollment prerequisites are SDK-independent and covered by the Auth0 agent skill's passkeys reference.
