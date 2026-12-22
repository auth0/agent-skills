# Auth0 Custom Token Exchange

Trade an external identity provider's token (partner IdP, legacy auth server, another issuer) for Auth0 tokens with no interactive login. Auth0's implementation of the [RFC 8693](https://datatracker.ietf.org/doc/html/rfc8693) token-exchange grant. Do not use it when a standard login or client-credentials already fits; CTE is for a subject that arrives already authenticated by something else.

## Rules (every SDK)

- Call the SDK's exchange method. Never hand-roll the `/oauth/token` token-exchange POST in app code.
- Public clients (spa-js, react, Auth0.swift, Auth0.Android, react-native-auth0) send `client_id` only, never a `client_secret`.
- Confidential SDKs authenticate with the app's client credentials, loaded from the environment.
- The subject token is transport-only. Pass the raw value, never a `Bearer `-prefixed header value (auth-js, server-js, server-python and api-python reject the prefix; the other SDKs forward it to the Action). Take it from the request body or `Authorization` header, never a URL query string. Never log or persist it.
- Where the SDK has a session or credential store, let it hold the result; don't persist tokens yourself.

## SDK methods

Use the Session method to sign the user in, the Tokens-only method to get tokens without changing who is signed in. Read the file for the detected SDK.

| SDK | Session | Tokens only | Read |
|---|---|---|---|
| `@auth0/auth0-spa-js` | `loginWithCustomTokenExchange` | `customTokenExchange` | `Read: references/feature-custom-token-exchange/auth0-spa-js.md` |
| `@auth0/auth0-react` | `useAuth0().loginWithCustomTokenExchange` | `useAuth0().customTokenExchange` | `Read: references/feature-custom-token-exchange/auth0-react.md` |
| `@auth0/nextjs-auth0` | none | `auth0.customTokenExchange` (server only) | `Read: references/feature-custom-token-exchange/nextjs-auth0.md` |
| `@auth0/auth0-auth-js` | none | `AuthClient#exchangeToken` (no `connection`) | `Read: references/feature-custom-token-exchange/auth0-auth-js.md` |
| `@auth0/auth0-server-js` | `loginWithCustomTokenExchange` | `customTokenExchange` | `Read: references/feature-custom-token-exchange/auth0-server-js.md` |
| `auth0-server-python` | `login_with_custom_token_exchange` | `custom_token_exchange` | `Read: references/feature-custom-token-exchange/auth0-server-python.md` |
| `auth0-api-python` | none | `ApiClient.get_token_by_exchange_profile` | `Read: references/feature-custom-token-exchange/auth0-api-python.md` |
| `Auth0.swift` | `authentication().customTokenExchange`, then `CredentialsManager.store` | `authentication().customTokenExchange` | `Read: references/feature-custom-token-exchange/auth0-swift.md` |
| `Auth0.Android` | `AuthenticationAPIClient#customTokenExchange`, then `saveCredentials` | `AuthenticationAPIClient#customTokenExchange` | `Read: references/feature-custom-token-exchange/auth0-android.md` |
| `react-native-auth0` | `useAuth0().customTokenExchange` (stores) | `Auth0#customTokenExchange` (not stored on iOS/Android) | `Read: references/feature-custom-token-exchange/react-native-auth0.md` |

## Tenant setup

Plan: B2C Professional, B2B Professional or Enterprise. The client must be first-party and OIDC-conformant; read back `is_first_party` and `oidc_conformant` with `auth0 apps show <client-id> --json`. Other command syntax (Actions create and deploy, `--data`) is in the `tooling-cli` reference.

1. Enable CTE on the client, and enable the connection the Action uses for that client (a custom DB with import mode on works only with `setUserById`):
   `auth0 apps update <client-id> --allow-any-profile-of-type custom_authentication`
2. Create the Action on the `custom-token-exchange` trigger and **deploy it before step 3**; an undeployed Action can't be bound to a profile.
3. Create the profile that maps the subject token type to the Action:
   `auth0 token-exchange create --name "<name>" --subject-token-type <uri> --action-id <action-id> --type custom_authentication`

The Action (step 2), smallest correct form:

```js
exports.onExecuteCustomTokenExchange = async (event, api) => {
  // Your own helper: verify signature, issuer, audience and expiry of the external token.
  // Return null for an invalid token (so the reject below runs); throw only for unexpected
  // failures such as a JWKS or identity-provider fetch error.
  const claims = await validateSubjectToken(event.transaction.subject_token);
  if (!claims) {
    api.access.rejectInvalidSubjectToken('Invalid subject token');
    return;
  }
  // Call exactly one of setUserById(existingUserId) or setUserByConnection(...).
  api.authentication.setUserByConnection(
    'Username-Password-Authentication',
    { user_id: claims.sub, email: claims.email, email_verified: false },
    { creationBehavior: 'create_if_not_exists', updateBehavior: 'none' },
  );
};
```

- `subject_token_type`: a URI starting with `urn:` or `https://`, 8–100 characters, unique per tenant (409 on a duplicate). Reserved namespaces you can't use: `urn:ietf`, `urn:auth0`, `urn:okta`, `http(s)://auth0.com`, `http(s)://okta.com`. The request's value must equal the profile's.
- The target API must have **Allow Skipping User Consent** on, because consent can't be collected in a non-interactive exchange: `auth0 apis update <api-id> --data '{"skip_consent_for_verifiable_first_party_clients":true}'`.

## Errors

| Error | Meaning |
|---|---|
| `invalid_request` | The Action called `rejectInvalidSubjectToken` (these rejections feed Suspicious IP Throttling). |
| `429 too_many_attempts` | Suspicious IP Throttling, on by default (threshold 10 failed attempts per IP, refilling at 6 per hour). |
| `mfa_required` | MFA is required (tenant policy or a post-login Action) and the response carries an `mfa_token` for the MFA API. Continue with the MFA API only if the SDK surfaces the token; `@auth0/nextjs-auth0` does not (see its file). Not supported when the Action sets an actor or the exchange is associated with an Organization. |

## Scope

Delegation (`actor_token` / `actor_token_type`, `api.authentication.setActor`, the `act` claim) uses this same grant and Action but is out of scope here. The `on_behalf_of_token_exchange` profile type is a different feature.
