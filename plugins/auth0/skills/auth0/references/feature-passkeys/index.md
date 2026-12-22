# Auth0 Passkeys

Let users sign up and log in with a **passkey** (WebAuthn) as a primary sign-in method, or let a signed-in user **add** a passkey to their account (My Account API). A passkey is offered alongside the password on a database connection. Existing passwords stay valid, and the connection must keep password authentication enabled.

## When to use / when NOT to use

**Use when** the app must let users sign up with a passkey, log in with one, or enroll an additional passkey as a self-service account action.

**Do NOT use this reference when:**

- A passkey or security key is a **second factor** on top of a password login: use `feature-mfa`.
- The task is a **hosted self-service portal** for passkey management: use `feature-universal-portals`.
- The task is only tenant provisioning with no application behavior: defer to `tooling-*`.

## Pick a mode

- **Web apps** (SPA, Next.js, server-rendered JS, Python) have two documented modes:
  - **Universal Login passkeys:** enable passkeys on the connection and the hosted login page offers them. The app's existing login redirect needs no passkey code, and `screen_hint` only picks the login or signup screen. Use this mode when the app needs no passkey UI of its own; nextjs-auth0 recommends it.
  - **SDK passkey API:** use it when the user asks to add passkey sign-up or sign-in to the app itself (passkey buttons or forms, embedded or custom login). If the app already redirects to Universal Login and passkeys are already enabled on the connection, the hosted page already offers them, so a request to add passkey sign-up or sign-in means this mode. Every SDK in the table below has one; never claim it doesn't.
  - A `*.auth0.com` domain or a `localhost` URL in the app's config doesn't change the mode, so the code mustn't branch on it either: no domain check that hides the passkey calls or falls back to a Universal Login redirect. Build the requested flow and tell the user that the passkey APIs need the SDK initialized with the custom domain, and the app served from the rpId domain.
- **Native apps** (iOS, Android, React Native): use the SDK's native passkey API.

## How the in-app flow works

1. **Challenge:** ask Auth0 for a WebAuthn challenge (signup or login). It returns an `authSession` and the public-key options.
2. **Ceremony:** the platform creates (signup, enrollment) or gets (login) the credential: `navigator.credentials.create()` / `.get()` on web, `ASAuthorizationController` on Apple platforms, `CredentialManager` on Android. On web, when you call the Auth0 API directly or use a server SDK, the challenge's binary fields are base64url strings; decode them first. Browser SDK methods that return a ready-to-use `publicKey` need no decoding (the leaf says which).
3. **Token exchange:** send the credential and `authSession` back on the passkey grant to get tokens or a session.

The exchange can fail with `mfa_required` and an `mfa_token`, and no session exists yet: continue with `feature-mfa`. A post-login Action can skip MFA for passkey logins.

## Tenant configuration

- **Connection:** read the connection first (the `GET` returns `options` only with the `read:connections_options` scope; if `options` is missing, stop and report the missing scope instead of rebuilding it), then `PATCH` the **full** `options` object (it is replaced, and needs `update:connections_options`), changing only what was asked: `options.authentication_methods.passkey.enabled: true`, and `options.passkey_options.progressive_enrollment_enabled` if existing users should be nudged. Leave `local_enrollment_enabled` and `challenge_ui` alone unless asked. Prerequisites such as Identifier First and no custom login page are covered by `tooling-*`.
- **Custom domain:** required for the passkey APIs (in-app web UI and native apps), which don't work on `*.auth0.com`. For Universal Login passkeys it is recommended, because passkeys stop working if the domain later changes. Check with `auth0 domains list`; creating one is covered by `tooling-*`.
- **Relying party ID (rpId):** the domain passkeys are bound to; by default the custom domain. It can be set to a parent domain in Tenant Settings so one passkey works across subdomains; changing it makes existing passkeys unusable.
- **Passkey grant (passkey APIs only):** enable it on the application, via Dashboard > Applications > {app} > Advanced Settings > Grant Types > **Passkey** (grant type `urn:okta:params:oauth:grant-type:webauthn`).
  - CLI: read the current list with `auth0 api get "clients/<CLIENT_ID>" -q "fields=grant_types"`, then `auth0 api patch "clients/<CLIENT_ID>" --data '{"grant_types":[<existing grants>,"urn:okta:params:oauth:grant-type:webauthn"]}'`. The PATCH replaces the whole array, so keep the existing grants.
  - `auth0 apps update --grants` has no value for this grant, so it can't set it.
- **Web (in-app UI):** serve the app from the rpId domain or a subdomain of it (plain `localhost` fails the ceremony), and add that origin to Allowed Web Origins and Allowed Origins (CORS).
- **Native:**
  - Set Dashboard > Application > Advanced Settings > **Device Settings** (iOS: Team ID and App ID; Android: package name and SHA-256 signing-certificate fingerprint).
  - Auth0 then hosts `apple-app-site-association` and `assetlinks.json` on the custom domain.
  - iOS also needs the Associated Domains entitlement `webcredentials:<custom domain>`.
- **Client credentials:** `/passkey/register` and `/passkey/challenge` accept only `client_secret` on a confidential client (not private-key JWT or mTLS). The token exchange accepts public clients, but some server SDKs still require client credentials (see the leaf).

## Enrollment (My Account API)

Adding a passkey for a signed-in user needs the My Account API activated on the tenant and an access token for `https://{yourCustomDomain}/me/` with scope `create:me:authentication_methods`. The SDK helpers that mint that token from the session's refresh token need `offline_access` and an MRRT policy on the application for that audience and scope.

Use the SDK's own My Account client, never hand-rolled `/me/v1` calls, and never store the `/me/` token as the user's login credentials.

## Identifier verification

Identifier verification at signup (one-time codes for email or phone) is Early Access and needs tenant enablement. Implement it only when the connection requires it; the leaf names the SDK hook and its minimum version.

## Example code snippets

If the installed SDK package ships its own passkey guidance, prefer it (for example `node_modules/@auth0/nextjs-auth0/skills/passkeys/SKILL.md` or `guides/passkeys.md`). When the package can't be read (compiled SDKs), use the guidance at the matching GitHub release tag. Otherwise, find the detected SDK's row below and **Read** its file; it has exact method/option names and the minimum version. No matching row? Use the mechanics above with the Authentication API.

| SDK | Flow(s) | Reference (Read this file) |
|---|---|---|
| `@auth0/auth0-react` | signup, login | `references/feature-passkeys/auth0-react.md` |
| `@auth0/auth0-vue` | signup, login | `references/feature-passkeys/auth0-vue.md` |
| `@auth0/auth0-angular` | signup, login | `references/feature-passkeys/auth0-angular.md` |
| `@auth0/auth0-spa-js` | signup, login | `references/feature-passkeys/auth0-spa-js.md` |
| `@auth0/nextjs-auth0` | signup, login, enrollment | `references/feature-passkeys/nextjs-auth0.md` |
| `@auth0/auth0-server-js` | signup, login | `references/feature-passkeys/auth0-server-js.md` |
| `@auth0/auth0-auth-js` | signup, login | `references/feature-passkeys/auth0-auth-js.md` |
| `auth0-server-python` | signup, login | `references/feature-passkeys/auth0-server-python.md` |
| `Auth0.swift` (iOS/macOS/visionOS) | signup, login, enrollment | `references/feature-passkeys/auth0-swift.md` |
| `Auth0.Android` | signup, login, enrollment | `references/feature-passkeys/auth0-android.md` |
| `react-native-auth0` (including react-native-web) | signup, login, enrollment | `references/feature-passkeys/react-native-auth0.md` |

## Gotchas

- SPA SDKs and react-native-web: a passkey login sets no session cookie, so without refresh tokens (and Refresh Token Rotation) later silent token calls fail with `login_required`. Keep the default in-memory cache even though the login then doesn't survive a page reload; use `cacheLocation: 'localstorage'` only if the user asks for persistence, since it exposes the tokens to XSS.
- Never return the token-exchange result (raw tokens or SDK session state) in a response or log it.

## References

Run `auth0 docs search "passkeys"` for the latest Auth0 docs on this topic.

[Auth0 passkeys documentation](https://auth0.com/docs/authenticate/database-connections/passkeys)
[Passkey APIs](https://auth0.com/docs/authenticate/database-connections/passkeys/passkey-apis)
