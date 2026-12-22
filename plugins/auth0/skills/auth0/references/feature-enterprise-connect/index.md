# Auth0 Enterprise Connect (B2B Connect - Enterprise)

Let a B2B app use Auth0 as a **stateless SSO relay**: the user types a work email, Auth0 runs Home Realm Discovery (HRD) on its domain, federates to that customer's enterprise IdP (SAML/OIDC) and returns identity claims. The SDK writes no Auth0 session and Auth0 issues **no refresh token**; the app owns its session end to end. The feature is **Early Access**. It has two shapes: an **app that embeds an Auth0 SDK** (the flow below) and the developer's **own or a managed authorization server** that federates to Auth0 (tenant setup only, no app code).

## When to use / when NOT to use

**Use when** the app must sign users in through their employer's IdP, chosen from the domain of the email they type; create the app's own session from the login result; and keep its existing login for every domain that is not federated.

**Do NOT use** for per-organization membership, roles or invitations with Auth0 as the session owner (`feature-organizations`). When the developer's own authorization server federates to Auth0, skip the app flow and go to "Auth server integration and customer onboarding (CLI)" below.

## The flow (app-embedded)

Enterprise Connect is an SDK API, not a bare `login_hint` redirect for every email: the browser can check the domain. SPA SDKs: `isFederatedDomain(...)`, then the ordinary redirect login with `login_hint` (react: `useEnterpriseConnect()`). Server SDKs: `startEnterpriseLogin` does both.

1. **Set the SDK's `enterpriseConnect` option** with the B2B Integration's Client ID (and secret for server SDKs). Server SDKs switch to relay mode: no Auth0 session, and session methods throw. SPA SDKs change no behaviour; they only warn about `useRefreshTokens`, `offline_access`, a static `organization`, or a logout without `federated: true`. Request `openid profile email` only, and pass only `login_hint`: never a static `organization` or `connection` (HRD resolves both).
2. **Collect the work email** in a login form.
3. **Discover, then redirect.** If the domain is federated, redirect to Auth0 with the email as `login_hint`. If not, continue to the app's **existing** login route. The domain helper resolves `false` when the domain is not federated or the lookup fails: it is a routing hint, not an access check.
4. **Handle the callback.** Server SDKs: create the **app's own** session from the callback claims and record that it came from Enterprise Connect. SPA SDKs: the SDK completes the exchange; read `org_id` from the ID-token claims.
5. **Check `org_id` against the app's own record of its customers** (for example the organization ID saved when that customer was onboarded) before trusting the login, server-side wherever the app trusts it; on no match, reject and log out (federated). If the app keeps no such record, don't add an allow-list that is empty by default (it rejects every login); say in the final message that `org_id` is not checked yet.
6. **Log out federated** on every logout path, with `returnTo` an absolute URL in the B2B Integration's Allowed Logout URLs. Without `federated` the IdP session survives and the next login silently reuses the previous enterprise user. Server: clear the app session, then send enterprise sessions through the SDK's federated logout (password sessions keep their existing sign-out). SPA: if the SDK reports the user authenticated, call `logout({ logoutParams: { federated: true, returnTo } })`; otherwise run the app's existing sign-out.

### Server vs SPA SDKs

| | Server / regular web SDKs | SPA SDKs |
|---|---|---|
| Discover + redirect | `startEnterpriseLogin` / `start_enterprise_login`; returns `null` (server-js, nextjs), `false` (express), `None` (Python) when not federated. Python raises on an empty or malformed email | `isFederatedDomain`, then `loginWithRedirect` with `login_hint` |
| Session | Session methods throw `enterprise_connect_not_supported`; the app keeps its own session | Tokens stay in the SDK's in-memory cache |
| Callback | The `completeInteractiveLogin` / `complete_interactive_login` result, or the `onCallback` hook (nextjs, express) | The SDK handles `code`/`state` (plain spa-js: `handleRedirectCallback`) |
| Federated logout default | On in the JS server SDKs and their mounted `/auth/logout`; **off in auth0-server-python** | **Off**: pass `federated: true` |

### Rules

- **SPA session:** keep tokens in the SDK's default in-memory cache. Never `cacheLocation: 'localstorage'` or copying tokens to `localStorage` / `sessionStorage`: any script on the page can read them. `useRefreshTokens` does nothing (no refresh token is issued), so an expired access token needs a new login. A full page load after the callback (`location.assign` / `replace` / `href`, a plain link) empties the in-memory cache: render in place or use the client-side router. Each existing guard or protected view must accept the app's own session **or** the SDK's authenticated user.
- **Server session:** keep only identity claims (`sub`, `email`, `name`, `org_id`), never the Auth0 access or ID token. Sign the cookie (HMAC, secret from the environment), `httpOnly`, `sameSite: lax`, `secure` in production, with its own expiry. Never mint a server session from claims the browser posts.
- Secrets come from the environment, with no literal fallback.
- Use the **B2B Integration's** Client ID and secret, not a regular SPA or web app client's.

## Example code snippets

Find the detected SDK's row and **Read** its file; it has the exact option and call names and the minimum version. For an SDK not listed, in-app Enterprise Connect support exists only in these SDKs: tell the user so, point them to the auth-server integration types below as the documented alternative, and do not hand-roll WebFinger or `/authorize`.

| SDK | Flow(s) | Reference (Read this file) |
|---|---|---|
| `@auth0/auth0-server-js` | `startEnterpriseLogin`, relay mode | `references/feature-enterprise-connect/auth0-server-js.md` |
| `@auth0/nextjs-auth0` | `startEnterpriseLogin`, `onCallback` | `references/feature-enterprise-connect/nextjs-auth0.md` |
| `@auth0/auth0-express` | `startEnterpriseLogin`, `onCallback` | `references/feature-enterprise-connect/auth0-express.md` |
| `auth0-server-python` | `start_enterprise_login` | `references/feature-enterprise-connect/auth0-server-python.md` |
| `@auth0/auth0-spa-js` | `isFederatedDomain` + redirect | `references/feature-enterprise-connect/auth0-spa-js.md` |
| `@auth0/auth0-react` | `useEnterpriseConnect` | `references/feature-enterprise-connect/auth0-react.md` |
| `@auth0/auth0-angular` | `isFederatedDomain` + redirect | `references/feature-enterprise-connect/auth0-angular.md` |
| `@auth0/auth0-vue` | `isFederatedDomain` + redirect | `references/feature-enterprise-connect/auth0-vue.md` |

`@auth0/auth0-express` apps resolve to `framework-express`, which covers `express-openid-connect` (`req.oidc`, `requiresAuth()`); none of it applies, so follow `auth0-express.md` only. Check the declared SDK range in `package.json` / `requirements.txt` against the **Minimum version** in the file and raise it if lower.

## Tenant configuration

A B2B Integration is a client carrying `b2b_integration_configuration`, created in the Dashboard (`https://manage.auth0.com/#/b2b-integrations`, **B2B Connect** > Create B2B Connect Integration) or through the Management API (below). The `auth0` CLI has no verb for B2B integrations, self-service profiles, organization client access or SSO tickets, so these use `auth0 api`; a plain `auth0 apps create` app is not a substitute. Other command syntax (for example `auth0 apps update` URL flags) is in `tooling-cli`.

### App-embedded (Application type)

Provisioning is separate from the app code: write the code against the credentials already in the environment, and in the final message note that they must belong to the B2B Integration.

| Setting | Where | Why |
|---|---|---|
| Allowed Callback URLs | B2B Integration client | The SDK's `redirect_uri` (server: `<base>/auth/callback`; SPA: the app origin, also in Allowed Web Origins) |
| Allowed Logout URLs | B2B Integration client | The absolute `returnTo` of the federated logout; otherwise Auth0 shows an error page |
| Local Resource Discovery | Tenant flag `flags.local_resource_discovery` | WebFinger discovery needs it; while off, the domain helper returns `false`. **Tenant-wide**: say so in the final message when you change it |
| Organization with a verified domain and an enabled enterprise connection, granted access to the B2B Integration | Each customer organization | HRD resolves org and connection from `login_hint` |
| Identifier First | Tenant (only if an org has more than one connection) | Lets Auth0 pick the connection without prompting |

```bash
auth0 api patch "tenants/settings" --data '{"flags":{"local_resource_discovery":true}}'
```

### Auth server integration and customer onboarding (CLI)

Use this to register the integration for the developer's own (or a managed) authorization server, then onboard a customer with a self-service setup link. This is the **OIDC** variant; a SAML auth server is set up through the Dashboard wizard.

```bash
# 1. Reuse a self-service (SSEC) profile, or create one (only "name" is required).
auth0 api get "self-service-profiles"
auth0 api post "self-service-profiles" --data '{"name":"<Profile name>"}'

# 2. Reuse an integration the Dashboard wizard created (look for b2b_integration_configuration
#    in `auth0 api get clients`). Otherwise register one. The callback is the AUTH SERVER's.
#    integration_type: own auth server -> custom_auth_server; managed (Cognito, PingOne,
#    Ory, Keycloak, Transmit) -> third_party. sso_profiles holds at most 1 entry.
auth0 api post "clients" --data '{
  "name": "<Integration name>",
  "app_type": "regular_web",
  "callbacks": ["<auth-server-callback-url>"],
  "grant_types": ["authorization_code"],
  "b2b_integration_configuration": {
    "integration_type": "custom_auth_server",
    "sso_profiles": ["<profile-id>"]
  }
}'

# 3. The customer's organization (or reuse: auth0 orgs list).
auth0 orgs create --name <org-slug> --display "<Customer Name>"

# 4. Grant the organization access to the integration client; without it the customer's
#    connection never surfaces at login.
auth0 api post "organizations/<org-id>/clients" \
  --data '{"clients":[{"client_id":"<client-id>","use_for_member_access":true}]}'

# 5. The SSO ticket: creates the connection, enables it for the org and the client, and makes
#    the admin verify their domain (the API default "none" skips that step; HRD needs it).
auth0 api post "self-service-profiles/<profile-id>/sso-ticket" --data '{
  "connection_config": {"name": "<connection-name>"},
  "enabled_organizations": [{"organization_id": "<org-id>", "assign_membership_on_login": true}],
  "enabled_clients": ["<client-id>"],
  "domain_aliases_config": {"domain_verification": "required"},
  "use_for_organization_discovery": true
}'
```

The response is `{"ticket":"https://..."}`; return that URL for the developer to send to the customer's IT admin. It expires after `ttl_sec` (default and maximum 432000 s, 5 days); generate a new one if it is lost or expired.

- **Do not create the enterprise connection yourself** (`auth0 connections create`, or `enabled_connections` on the org). The ticket's `connection_config` provisions it, and the customer's admin configures their IdP and domain through the ticket.
- **Set `grant_types` explicitly** to `["authorization_code"]` (`auth0 apps create --type regular` would add implicit, `refresh_token` and `client_credentials`). Never add `refresh_token` or `offline_access`.
- A `custom_auth_server` / `third_party` integration needs no app code. The developer registers Auth0 as an upstream OIDC IdP in their auth server (issuer `https://<tenant-domain>/`, this client's ID and secret). The developer reads the secret with `auth0 apps show <client-id> -r`; do not run it yourself or write the secret to a file, as `-r` prints `client_secret` and `signing_keys` into your tool output.
- To decide which users to send to Auth0, the auth server can query WebFinger (`/.well-known/webfinger?resource=urn:auth0:discovery:domain:<domain>&rel=http://openid.net/specs/connect/1.0/issuer`, needs Local Resource Discovery) or keep its own domain map synced from `connection.*` events via `auth0 event-streams create`.

## Related capabilities

- `feature-organizations` - organizations, verified domains, members and roles; the organization that HRD resolves is configured there.
- The framework's quickstart in the Auth0 docs - the detected SDK's base integration (except `@auth0/auth0-express`, above).

## References

[B2B Connect - Enterprise](https://auth0.com/docs/get-started/b2b-connect-enterprise)
