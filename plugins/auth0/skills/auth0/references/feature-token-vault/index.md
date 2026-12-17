# Auth0 Token Vault

Let your app call a third-party API (Google Calendar, GitHub, Slack, Microsoft Graph, …) on the
user's behalf. Auth0 stores the provider's tokens: you send an Auth0 token in and get a fresh
**provider** access token out. This is not Custom Token Exchange, which returns Auth0 tokens for an
external token.

---

## Which app exchanges what

- **Web or server app with a session:** refresh-token exchange using the session's Auth0 refresh token. Login must request `offline_access`.
- **Backend API behind a SPA or native app:** access-token exchange of the verified incoming access token, authenticating as a **Custom API Client** linked to that API.
- **SPA (spa-js, react, angular):** Connected Accounts linking only. It needs refresh tokens and MRRT to reach the My Account API. The backend exchanges.
- **Public clients (SPA, native) never exchange.** Only confidential clients do.
- The user must have connected the account first. Otherwise the exchange returns 401.

---

## Rules

- Use the SDK method. Never hand-roll `/oauth/token` or `/me/v1/connected-accounts/*` where the SDK has one.
- The provider token stays on the server: never sent to the browser, never logged, never persisted by your app. Secrets come from the environment.
- Verify the incoming token's signature, `iss`, `aud`, `exp`, and scopes for the requested operation (and its DPoP proof when the scheme is `DPoP`) before using it as a subject token.
- Send no `audience` or `resource` on the exchange. Omit `scope`: it is Early Access and can only narrow. Provider scopes are fixed when connecting.
- `scopes` passed when connecting take precedence over the connection's configured scopes. For Google, include `openid` and `profile` at a minimum.
- Organizations: sign the user in to the target organization before starting the connect flow.
- Errors: 401 means the user hasn't connected the account (most often), an invalid or expired subject token, or bad client credentials. Send a not-connected user through the connect flow, not back to login. No refresh token means log in again with `offline_access`. 403 means the client isn't permitted to perform the exchange.
- Deleting a connected account does not revoke the provider's tokens.
- Privileged Worker exchange and Cross App Access are Early Access and not covered.

---

## Protocol (stacks without an SDK)

`POST https://<domain>/oauth/token` as a confidential client, form-encoded:
`grant_type=urn:auth0:params:oauth:grant-type:token-exchange:federated-connection-access-token`,
`subject_token`, `subject_token_type` (`urn:ietf:params:oauth:token-type:refresh_token` or `...:access_token`),
`requested_token_type=http://auth0.com/oauth/token-type/federated-connection-access-token`,
`connection`, and `login_hint` only for several accounts on one connection.
The response has `access_token`, `expires_in` and `scope`.

---

## SDK references

Read the file for the detected SDK. Each states its minimum version.

| SDK | What it does | Read this file |
|---|---|---|
| `@auth0/nextjs-auth0` | Refresh-token exchange + Connected Accounts | `Read: references/feature-token-vault/nextjs-auth0.md` |
| `auth0-server-python` | Refresh-token exchange + Connected Accounts | `Read: references/feature-token-vault/auth0-server-python.md` |
| `@auth0/auth0-server-js` | Refresh-token exchange from the session | `Read: references/feature-token-vault/auth0-server-js.md` |
| `@auth0/auth0-auth-js` | Refresh- or access-token exchange | `Read: references/feature-token-vault/auth0-auth-js.md` |
| `@auth0/auth0-api-js` (API) | Access-token exchange | `Read: references/feature-token-vault/auth0-api-js.md` |
| `auth0-api-python` (API) | Access-token exchange | `Read: references/feature-token-vault/auth0-api-python.md` |
| `@auth0/auth0-spa-js` | Connected Accounts linking only | `Read: references/feature-token-vault/auth0-spa-js.md` |
| `@auth0/auth0-react` | Connected Accounts linking only | `Read: references/feature-token-vault/auth0-react.md` |
| `@auth0/auth0-angular` 2.5.0+ | Connected Accounts linking only: `AuthService.connectAccountWithRedirect(options)`, same options and `useRefreshTokens` + `useMrrt` config as spa-js. The result arrives on `appState$` as `connectedAccount`. | inline |
| `Auth0.AspNetCore.Authentication` 1.9.0+ | Refresh-token exchange: `await HttpContext.GetAccessTokenForConnectionAsync(new AccessTokenForConnectionRequest { Connection = "google-oauth2" })`. Returns `null` (not an exception) when there is no refresh token or the exchange fails. Needs `UseRefreshTokens = true` (in `WithAccessToken`) and a `ClientSecret`. No connect flow. | inline |
| `auth0-fastapi` 1.0.0b5+ | Wraps auth0-server-python. `mount_connected_account_routes=True` mounts `GET /auth/connect?connection=…&scopes=…&returnTo=…` and handles `connect_code` on `/auth/callback` (not combinable with `mount_connect_routes`). `auth_client.client` is the underlying `ServerClient`: login scope and exchange as in the server-python file. | inline |

**Not supported** (no Token Vault API):

| SDK | What to do instead |
|---|---|
| `Auth0.Android`, `Auth0.swift`, `react-native-auth0`, `auth0-oidc-client-net` | Public clients: link the account in a browser or web flow, call your backend with an Auth0 access token, and let the backend do the access-token exchange. |
| `auth0-spring-security-api`, `aspnetcore-api`, `go-jwt-middleware` | JWT validation only. Call the documented exchange (Protocol block) from that backend, or run it in a service that uses a supported SDK. |

---

## Tenant setup

1. **Refresh-token-exchange app:** first-party, confidential, OIDC-conformant, with `grant_types` including `authorization_code`, `refresh_token` and the Token Vault URN. `auth0 apps update --grants` cannot set the Token Vault grant (unknown values become `""`). Set it with `auth0 apps update <client-id> --data '{"grant_types":[…]}'`. The array is the full set the client may use, so read the current list and send the merged one.
2. **Rotation off** on the app that performs the refresh-token exchange only. A SPA that only links accounts can keep rotation, and MRRT works with rotating tokens.
3. **Access-token exchange:** create a Custom API Client. `auth0 apps create --name "<api-name> Token Vault Client" --type resource_server --resource-server-identifier <api-identifier>` sets the Token Vault grant by default. The identifier can't be changed later.
4. **Connection:** turn on *Connected Accounts for Token Vault* (`connected_accounts.active: true`, Dashboard *Purpose*). Enable it for the app the user signs in and connects through: the web app, or the SPA's own client for spa-js, react and angular. Google: enable *Offline Access*.
5. **Login API:** if the login requests an `audience`, that API must have *Allow Offline Access* on, or no refresh token is issued.
6. **Connect flows:** in the Dashboard, activate the My Account API (`https://<domain>/me/`) and authorize the login app for user access with `create:me:connected_accounts`, `read:me:connected_accounts` and `delete:me:connected_accounts`. Enable *Allow Skipping User Consent* on it (MRRT only works for APIs that allow skipping consent and for first-party apps). Add a Multi-Resource Refresh Token policy for `https://<domain>/me/` with those scopes to the login app's `refresh_token.policies`, keeping the other `refresh_token` fields you read back. The My Account API accepts DPoP-bound tokens by default. Don't set it to *require* DPoP when auth0-server-python links accounts, because that SDK's Connected Accounts calls send Bearer tokens.
7. **MFA policy *Always* makes the exchange fail.** The docs say to set it to *Never*. Don't drop MFA: enable *Customize MFA Factors using Actions* and enforce MFA from a post-login Action, skipping only when `event.transaction.protocol === 'oauth2-token-exchange-federated-connection'`.
