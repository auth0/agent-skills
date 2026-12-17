---
name: token-vault
description: Use when adding Token Vault (Connected Accounts / calling third-party APIs with the user's connection token) to an app built with @auth0/auth0-auth-js — exchanging an Auth0 refresh token or access token for the provider token.
---

# @auth0/auth0-auth-js — Token Vault

**Minimum version:** 1.2.0 (`AuthClient#exchangeToken` with `connection`); `statusCode` on its errors needs 1.13.0.

`AuthClient#exchangeToken` does the Token Vault exchange. It has no Connected Accounts / My Account API methods, so the user must already have connected the account.

## Exchange a token

```ts
import { AuthClient } from '@auth0/auth0-auth-js';

const authClient = new AuthClient({
  domain: process.env.AUTH0_DOMAIN!,
  clientId: process.env.AUTH0_CLIENT_ID!,
  clientSecret: process.env.AUTH0_CLIENT_SECRET!, // confidential client required
});

async function getGoogleToken(auth0RefreshToken: string) {
  const { accessToken, expiresAt } = await authClient.exchangeToken({
    connection: 'google-oauth2',
    subjectToken: auth0RefreshToken,
    subjectTokenType: 'urn:ietf:params:oauth:token-type:refresh_token',
  });
  return { accessToken, expiresAt };
}
// In a backend API: subjectToken = the verified incoming access token,
// subjectTokenType 'urn:ietf:params:oauth:token-type:access_token', and the Custom API Client's credentials.
```

## Gotchas

- `exchangeToken` is a Token Vault exchange only when `connection` is present. Without it, it is Custom Token Exchange, a different grant.
- `subjectTokenType` defaults to the access-token type, so set it explicitly for a refresh token.
- Don't pass `audience` or `resource` (it throws), and don't include a `Bearer ` prefix in `subjectToken` (it throws).
- Use `exchangeToken`, not the deprecated `getTokenForConnection`.
- A failure throws `TokenExchangeError`; `statusCode` 401 means no connected account, an invalid or expired subject token, or bad client credentials.
- `expiresAt` is Unix seconds, and the SDK doesn't cache.

Tenant setup (grant types, refresh-token rotation, Custom API Client, My Account API and MRRT policy, connection settings), the exchange protocol values, and Token Vault error codes are SDK-independent and covered by the Auth0 agent skill's Token Vault reference.
