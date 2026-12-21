# Auth0 Organizations

B2B organizations inside one Auth0 tenant: organization login, accepting invitations, reading `org_id` from tokens, enforcing it in APIs, and the tenant settings that make it work.

## Org login

- Send `organization` (the org ID, `org_...`) on the `/authorize` request through the SDK's **dedicated option** where one exists (Swift `.organization`, Android `.withOrganization`, React Native `organization`, server-js and server-python typed `organization`). Otherwise put it in the SDK's authorization-params bag. Never hand-build the authorize URL or pass raw `parameters`.
- An organization name works instead of the ID only when the tenant setting `allow_organization_name_in_authentication_api` is on.
- A per-login `organization` overrides any client-level default.
- Which SDKs check the returned org against the one you passed:
  - Checked: the auth0-spa-js family (React, Vue, Angular), auth0-server-js, Auth0.Android and auth0-oidc-client-net.
  - Checked only in part: auth0-auth-js (only if you pass `organization` to `getTokenByCode`), auth0-server-python (the typed `organization` field or the client default, not an org inside `authorization_params`) and Auth0.swift (only `.organization(...)`).
  - Not checked: nextjs-auth0 and express-openid-connect. Compare `org_id` yourself if the app serves only known orgs.

## Reading the organization

- `org_id` is in both the ID token and the access token. Client apps read it from the SDK's ID-token or session accessor. APIs read it from the verified access token. Never hand-decode a token.
- `org_name` is the organization's unique `name`, not its display name. It is in tokens only when `allow_organization_name_in_authentication_api` is on. Validate with `org_id`.
- Identify the org by `org_id`: return it as the identifier in responses and use it for checks and lookups. As a visible label, show `org_name` if present, else `org_id`. Never use a hardcoded label, and show no organization when `org_id` is absent.

## Accepting invitations

The invitation link is `<login route>?invitation=...&organization=...&organization_name=...`, where the login route is the app's Application Login URI (or the tenant-wide `default_redirection_uri`).

- The route reads `invitation` and `organization` from the link and passes **both** to `/authorize`: the link's own `organization`, not a configured default org. `organization_name` is not sent.
- Don't reject an invitation, before or after login, because its `organization` differs from the app's default org; the default is what plain login sends, not a list of trusted orgs. After login, check `org_id` against the app's own record of the orgs it serves only if the app already keeps one; don't build one from the default org. That record must include orgs users are invited to.
- The link host is your login route's host, never the Auth0 domain. Don't filter or verify links by the tenant domain.
- Native apps: the login route must be an `https` URL that opens the app (Android App Link or iOS Universal Link). Register it, or invitations never reach the app.

## Protecting an API

- Reject a token whose `org_id` is missing or not one the API serves (one ID or a list), then scope data by `org_id`. A valid token proves membership in some org, not in one your API serves.
- Prefer the SDK's built-in policy where it exists (auth0-api-js, auth0-api-python). Otherwise compare `org_id` after verifying the token.

## Configuration values

Don't rewrite the configured Auth0 domain; it may be a custom domain.

## Tenant configuration

Use the CLI or Terraform; full command syntax is in the tooling reference.

Two settings live on the **application**, not the organization: `organization_usage` and `organization_require_behavior`.

| Field | Values | Meaning |
|---|---|---|
| `organization_usage` | `deny` / `allow` / `require` | `deny`: users cannot log in through an organization. `allow`: a login may carry an org. `require`: every login must carry one |
| `organization_require_behavior` | `no_prompt` / `pre_login_prompt` / `post_login_prompt` | How the org is resolved when one is required. `pre_login_prompt` asks the user before credentials |

- "No login outside an organization": `organization_usage: require`.
- "Choose the organization up front, before credentials": `organization_require_behavior: pre_login_prompt`.
- Accept invitations, org otherwise optional: `allow` with `no_prompt`.

```bash
auth0 apps update <client-id> --organization-usage require --organization-require-behavior pre_login_prompt
```

Enable a connection **on the organization** with `POST organizations/<org-id>/enabled_connections` (`connection_id`, `assign_membership_on_login`). Without it, members cannot log in. This is separate from enabling the connection for the application's clients.

Invitations need two things before `auth0 orgs invitations create`:

1. The invitation's `client_id` app has `organization_usage` of `allow` or `require`.
2. A login route exists. Prefer setting the app's **Application Login URI** (`initiate_login_uri`) over the tenant `default_redirection_uri`, which is tenant-wide: read it first and restore it (`""` if it was empty) if you change it. Either must be `https` and cannot be `localhost`. Without a login route the call fails with a 400.

## SDK references

If the installed package ships organizations guidance, prefer it (for example `node_modules/@auth0/nextjs-auth0/skills/organizations/SKILL.md`). When the package can't be read, use the guidance at the matching GitHub release tag. Otherwise, find the detected SDK's row below and **Read** its file; it has exact option names and the minimum version. No matching row? Use the mechanics above.

| SDK | Reference (Read this file) |
|---|---|
| `@auth0/auth0-react` | `references/feature-organizations/auth0-react.md` |
| `@auth0/auth0-spa-js` | `references/feature-organizations/auth0-spa-js.md` |
| `@auth0/auth0-vue` | `references/feature-organizations/auth0-vue.md` |
| `@auth0/auth0-angular` | `references/feature-organizations/auth0-angular.md` |
| `@auth0/nextjs-auth0` | `references/feature-organizations/nextjs-auth0.md` |
| `express-openid-connect` | `references/feature-organizations/express-oidc.md` |
| `react-native-auth0` | `references/feature-organizations/react-native-auth0.md` |
| `Auth0.swift` | `references/feature-organizations/auth0-swift.md` |
| `Auth0.Android` | `references/feature-organizations/auth0-android.md` |
| `Auth0.OidcClient.*` (.NET WPF/WinForms/UWP/MAUI/AndroidX/iOS) | `references/feature-organizations/auth0-oidc-client-net.md` |
| `@auth0/auth0-server-js` | `references/feature-organizations/auth0-server-js.md` |
| `@auth0/auth0-auth-js` | `references/feature-organizations/auth0-auth-js.md` |
| `auth0-server-python` | `references/feature-organizations/auth0-server-python.md` |
| `@auth0/auth0-api-js` (API) | `references/feature-organizations/auth0-api-js.md` |
| `express-oauth2-jwt-bearer` (API) | `references/feature-organizations/express-oauth2-jwt-bearer.md` |
| `go-jwt-middleware` (API, Go) | `references/feature-organizations/go-jwt-middleware.md` |
| `auth0-api-python` (API, Python) | `references/feature-organizations/auth0-api-python.md` |
| `Auth0.AspNetCore.Authentication.Api` (API, .NET) | `references/feature-organizations/aspnetcore-api.md` |

## References

Run `auth0 docs search "organizations"` for the latest Auth0 docs. See also https://auth0.com/docs/manage-users/organizations.
