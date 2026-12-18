# Auth0 MFA

Require a second authentication factor - during login, or step-up before a sensitive action - and enforce it where it cannot be bypassed: on the tenant and on your API. MFA layers on top of an existing login; for a first login use the framework's quickstart in the Auth0 docs.

## When to use / when NOT to use

**Use when** the app must require a second factor for all logins, step up to MFA before a sensitive action (payment, settings change, admin operation), require MFA conditionally (risk, role, client, scopes), or meet a compliance obligation (PCI-DSS, SOC 2, HIPAA).

**Do NOT use** for adding initial login/logout (the framework's quickstart), for passkeys as the *primary* passwordless login (a login concern; still route here for the enrollment surface), or for tenant provisioning with no app behavior (`tooling-*`).

## Enforcement points

MFA must be enforced in two independent places; getting either wrong ships a bypass:

1. **Tenant / login flow** - Guardian policy or Action decides MFA is required and challenges the user. See "Tenant configuration".
2. **Application** - triggers the step-up and *verifies* the result. Triggering alone enforces nothing.

Pick one mechanic:

- App redirects to Universal Login (regular web app or SPA) -> **browser step-up**.
- App collects credentials itself (direct-grant or passwordless backend, e.g. `@auth0/auth0-auth-js`, `@auth0/auth0-server-js`) -> **API-driven MFA**.

### Browser step-up

1. **Trigger.** Send the authorization request with the PAPE multi-factor `acr_values` and `max_age=0` (forces a fresh challenge so a live session cannot satisfy it silently):

   ```
   GET /authorize?...&acr_values=http://schemas.openid.net/pape/policies/2007/06/multi-factor&max_age=0
   ```

2. **Verify** completion with the signal for your audience (table below).
3. **Enforce** that signal server-side on every protected endpoint, rejecting when absent. A frontend check is UX, never security.
4. **Conditional MFA:** require it from a post-login Action calling `api.multifactor.enable(...)`.

| Your context | Verify with |
|---|---|
| Session-managing SDK (web app) | The `amr` claim (contains `mfa` when MFA completed) from the SDK's own session / current-user accessor - already verified. |
| Resource API (raw bearer token) | The high-value **scope** (e.g. `transfer:funds`) on the access token, via your existing scope-check middleware. This proves MFA only if a tenant post-login Action requires MFA whenever that scope is requested (e.g. keyed on `event.transaction.requested_scopes`); without it the scope proves nothing. For `express-oauth2-jwt-bearer`, pass all scopes to `requiredScopes` as one space-separated string or array; `requiredScopes('a', 'b')` silently drops `b`. |
| Frontend | Nothing - any `amr` check is UX only. |

A silent token request may surface `mfa_required`; re-authenticate interactively. `amr` contains `mfa` when MFA completed, but it is not on access tokens by default and is not a reliable record of which factor ran. To enforce a **specific** factor, have a post-login Action copy `event.authentication.methods[].type` into a custom claim. The copying Action must run after the challenge completes: `api.multifactor.enable()` defers its challenge to the end of the login, so `methods` lacks the factor on that login. Challenge with `api.authentication.challengeWith()` instead (later Actions wait for it). It and `enrollWith()`/`enrollWithAny()` need Universal Login (not Classic) and the **Customize MFA Factors using Actions** setting (Dashboard > Security > Multi-factor Auth > Additional Settings). Copy the factor in a subsequent Action. Branch on `event.user.enrolledFactors`: `challengeWith()` fails the login if none of the requested factors is enrolled. A user with no factor gets `api.authentication.enrollWith()`/`enrollWithAny()`; a user with other factors must first complete a challenge with one of them, then enroll the required factor in a subsequent Action (enrolling without a prior challenge fails). Action-defined MFA refines the Guardian policy rather than replacing it; with `all-applications` set, an Action can only add conditions.

### API-driven MFA (no-redirect flows)

Sign-in returns an `mfa_required` error carrying an `mfa_token`. Each step is a method on the SDK's MFA client; never hand-roll the token grant or MFA API URLs.

1. **Read the token.** Catch `mfa_required`; read `mfa_token`.
2. **Branch on enrollment.**
   - *No factor yet* -> associate (enroll). OTP returns a `barcode_uri` to render as QR; out-of-band (SMS/voice/email/push) returns an `oob_code`. Verify a just-enrolled factor with the enrollment response; no extra challenge. Recovery codes are returned on first enrollment.
   - *Already enrolled* -> **always challenge** the existing authenticator before verify. OOB needs the challenge to deliver the code; challenge OTP too for one uniform flow, except where the SDK's file says its MFA client issues only out-of-band challenges (Auth0 lets an OTP factor skip the challenge).
3. **Verify to finish**, always with the `mfa_token`: `otp` for OTP codes; the `oob_code` (plus `binding_code` when needed) for out-of-band; `recovery_code` via its own recovery-code grant, whose response also carries a new `recovery_code` to show the user once. Success returns tokens like an ordinary sign-in.
4. **Self-service management.** List and remove factors via the MFA client, not the Management API. **Removal needs a post-MFA access token** (`https://{yourDomain}/mfa/` audience + `remove:authenticators` scope); the `mfa_token` alone does not authorize `DELETE`. Listing with that same access token also needs `read:authenticators`.

### MFA token handling (every backend SDK)

The `mfa_token` is a bearer credential. Never put it in a URL or query string, never log it, and hold it only briefly in an httpOnly, Secure cookie or a server-side session. Never persist `barcodeUri`, the OTP `secret`, or recovery codes (cookies included); return them once in the response.

### `amr` claim values

`pwd` password · `mfa` MFA completed · `otp` TOTP authenticator app · `sms` SMS code · `email` email code · `hwk` hardware key (WebAuthn security key) · `swk` software key · `pop` proof of possession · `fed` federated (social / enterprise). The `acr` claim echoes the satisfied authentication context.

### Error responses

| Error | Cause | Handling |
|---|---|---|
| `mfa_required` | MFA not completed | Browser: re-authenticate interactively with step-up parameters. No-redirect: read `mfa_token`, drive the MFA API |
| `association_required` | No authenticator enrolled | Enroll (self-service or enrollment ticket), then challenge |
| `unsupported_challenge_type` | App supports none of the user's enrolled challenge types, or user not enrolled | Align the app's challenge types with enrolled authenticators (or enroll) - do NOT change tenant config first |
| `mfa_invalid_code` | Wrong OTP | Prompt to retry |
| `too_many_attempts` | Repeated failures | Back off; account may be temporarily blocked |

## Example code snippets

If the installed SDK package ships its own agent guidance, prefer it (for example `node_modules/@auth0/nextjs-auth0/skills/mfa/SKILL.md` or `guides/mfa.md`). When the package can't be read (compiled SDKs), use the guidance at the matching GitHub release tag. Otherwise, find the detected SDK's row below and **Read** its file; it has exact method/option names and the minimum version. No matching row? Use the language-neutral mechanics above. Several MFA API flows are Early Access (noted in the file) and need tenant enablement.

| SDK | Flow(s) | Reference (Read this file) |
|---|---|---|
| `@auth0/auth0-react` | popup step-up, MFA API | `references/feature-mfa/auth0-react.md` |
| `@auth0/auth0-vue` | popup step-up, MFA API | `references/feature-mfa/auth0-vue.md` |
| `@auth0/auth0-angular` | popup step-up, MFA API | `references/feature-mfa/auth0-angular.md` |
| `@auth0/auth0-spa-js` | popup step-up | `references/feature-mfa/auth0-spa-js.md` |
| `@auth0/nextjs-auth0` | step-up, MFA API, popup | `references/feature-mfa/nextjs-auth0.md` |
| `@auth0/auth0-auth-js` | MFA API | `references/feature-mfa/auth0-auth-js.md` |
| `@auth0/auth0-server-js` | MFA API | `references/feature-mfa/auth0-server-js.md` |
| `express-openid-connect` | redirect step-up | `references/feature-mfa/express-oidc.md` |
| `express-oauth2-jwt-bearer` (resource server) | API-side scope gate | `references/feature-mfa/express-oauth2-jwt-bearer.md` |
| `Auth0.swift` (iOS/macOS) | MFA API | `references/feature-mfa/auth0-swift.md` |
| `Auth0.Android` | MFA API | `references/feature-mfa/auth0-android.md` |
| `react-native-auth0` | MFA API | `references/feature-mfa/react-native-auth0.md` |
| `auth0-server-python` | step-up, MFA API | `references/feature-mfa/auth0-server-python.md` |
| `Auth0.OidcClient.*` (.NET native/desktop) | client-initiated step-up | `references/feature-mfa/oidc-client-net.md` |
| `go-jwt-middleware` (Go, resource server) | API-side scope gate | `references/feature-mfa/go-jwt-middleware.md` |
| `Auth0.AspNetCore.Authentication.Api` (resource server) | API-side scope gate | `references/feature-mfa/aspnetcore-api.md` |
| `spring-boot-starter-oauth2-resource-server` (Java) | API-side scope gate | `references/feature-mfa/spring-security-api.md` |
| `auth0-api-python` (Python resource server) | API-side scope gate | `references/feature-mfa/auth0-api-python.md` |

Resource-server rows do not run MFA: the API enforces the step-up **scope** the tenant issues post-MFA. `Auth0.OidcClient.*` is a native client that triggers step-up via `acr_values`. The JS SPA/framework SDKs (`auth0-react`, `auth0-vue`, `auth0-angular`, `auth0-spa-js`) drive step-up through the SDK's `interactiveErrorHandler: 'popup'` option rather than `acr_values`/`max_age=0`.

## Tenant configuration

Enable the factor first, then enforce. Enabling a factor alone never prompts anyone, and enforcing before any factor is enabled leaves users unable to complete MFA. Two independent enforcement paths:

- **Tenant-wide (Guardian policy)** - `guardian/policies` = `["all-applications"]` requires MFA on every login of every application.
- **Conditional (post-login Action)** - enable the factor and an Action calling `api.multifactor.enable(...)`; do **not** set `all-applications`, or MFA becomes mandatory everywhere.

CLI anchor for the tenant-wide path. SMS needs three separate commands; `guardian/factors/sms` rejects `message_type`/`provider` in its body (400):

```bash
# TOTP / Authenticator app
auth0 guardian factors set otp --enabled

# SMS - three separate commands required
auth0 guardian factors set sms --enabled
auth0 guardian factors phone set-message-types --message-type sms
auth0 guardian factors phone set-provider --provider auth0   # legacy phone config only; unified-phone tenants set the provider in Dashboard > Branding > Phone Provider

# Email
auth0 guardian factors set email --enabled

# Enforce MFA for all applications
auth0 guardian policies set --policy all-applications

# Verify
auth0 guardian factors list
auth0 guardian policies show   # ["all-applications"] = MFA prompted on every login; [] = no MFA policy configured
```

The full factor set, `confidence-score` (adaptive) policy, Terraform `auth0_guardian`, and MCP coverage live in the `tooling-*` reference; the Auth0 MCP server has no Guardian/MFA tool.

### MFA API surface (in-flow self-service)

The language-neutral floor every SDK wraps; do not call by hand. None need a Management API admin scope.

| Operation | Endpoint | Authorized by |
|---|---|---|
| Enroll | `POST /mfa/associate` | `mfa_token` if no active factor yet; else `enroll`-scoped access token (mfa audience) |
| List authenticators | `GET /mfa/authenticators` | `mfa_token` |
| Challenge | `POST /mfa/challenge` | `mfa_token` |
| Remove | `DELETE /mfa/authenticators/{id}` | post-MFA access token, `remove:authenticators`, mfa audience |
| Complete sign-in | `POST /oauth/token` (MFA grant) | `mfa_token` |

### Management API surface (admin only)

For acting on a user *by id* with a Management API token (admin dashboard, provisioning), not for users managing their own factors: `GET users/{id}/authentication-methods`, `DELETE users/{id}/authentication-methods/{authentication_method_id}`, `POST guardian/enrollments/ticket`.

## Common mistakes

| Mistake | Correct approach |
|---|---|
| Setting a Guardian policy before enabling any factor | Enable the factor first, then set the policy |
| Treating an enabled factor as enforcement | Enforce with a policy or a post-login Action |
| Reading `guardian/policies` as `[]` and assuming MFA is on | `[]` means available, not required; confirm a non-empty policy or an Action |
| Checking `amr` on a resource API's access token | Access tokens carry no `amr` by default; gate on the high-value scope |
| Re-verifying or hand-decoding tokens where the SDK already exposes verified claims (`jwt.decode`, `PyJWKClient`, manual JWKS) | Read `amr` from the SDK's verified accessor. Parsing an already-verified token is fine only where the SDK exposes no claims (e.g. the `afterCallback` session in express-openid-connect, where `req.oidc` can still hold the previous session) |
| Assuming the session accessor carries `amr` | Some SDKs keep only a default claim subset. `@auth0/nextjs-auth0` v4: copy `amr` into the session in `beforeSessionSaved`. `express-openid-connect`: use `req.oidc.idTokenClaims`, not the filtered `req.oidc.user` |
| Using the Management API for a user's own factors | Use the SDK's MFA client on the `mfa_token`; remove with a post-MFA `remove:authenticators` token |
| Skipping the challenge for an enrolled factor | Always challenge an enrolled authenticator (OTP included, unless the SDK's file says its client challenges only out-of-band factors), then verify |

## Related capabilities

- **Tenant setup and Actions** - `tooling-cli` / `tooling-terraform` own Guardian config and Action deployment.
- **Server-side enforcement** - the API quickstarts own the scope/claim middleware; resource APIs gate on the high-value scope, web/session backends check `amr`.

## References

Run `auth0 docs search "multi-factor authentication"` for the latest docs.

[Auth0 MFA docs](https://auth0.com/docs/secure/multi-factor-authentication)
[Step-Up Authentication](https://auth0.com/docs/secure/multi-factor-authentication/step-up-authentication)
