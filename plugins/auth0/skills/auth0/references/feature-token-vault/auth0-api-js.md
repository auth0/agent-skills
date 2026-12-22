---
name: token-vault
description: Use when adding Token Vault (Connected Accounts / calling third-party APIs with the user's connection token) to an app built with @auth0/auth0-api-js — a backend API that verifies the caller's access token, then exchanges it for the provider token.
---

# @auth0/auth0-api-js — Token Vault

**Minimum version:** 1.1.0 (`ApiClient#getAccessTokenForConnection`); 1.6.1 for DPoP-bound tokens, because earlier `getToken` throws `InvalidRequestError` on `Authorization: DPoP`. `err.statusCode` on exchange errors needs `@auth0/auth0-auth-js` 1.13.0, which api-js 1.7.0+ requires.

The backend API runs the access-token exchange as the Custom API Client linked to this API. The user must have connected the account already.

## Verify, then exchange

```ts
import { ApiClient, getToken } from '@auth0/auth0-api-js';

const apiClient = new ApiClient({
  domain: process.env.AUTH0_DOMAIN!,
  audience: process.env.AUTH0_AUDIENCE!,
  clientId: process.env.AUTH0_CLIENT_ID!,         // the Custom API Client linked to this API
  clientSecret: process.env.AUTH0_CLIENT_SECRET!,
});

app.get('/api/calendar', async (req, res, next) => {
  try {
    const accessToken = getToken(req.headers);          // Authorization header only
    await apiClient.verifyAccessToken({ accessToken }); // invalid -> 401, before any exchange
    const { accessToken: googleToken } = await apiClient.getAccessTokenForConnection({
      connection: 'google-oauth2',
      accessToken,                                      // raw token, no "Bearer " prefix
    });
    res.json({ ok: true }); // call Google server-side with googleToken; return only the data
  } catch (err) {
    next(err); // verification errors -> 401; token_for_connection_error: statusCode 401 -> 4xx, anything else -> 502
  }
});
```

## Gotchas

- If the front end sends DPoP-bound tokens, pass `scheme: 'dpop'`, `dpopProof: req.headers.dpop`, `httpMethod` and `httpUrl` to `verifyAccessToken`. Without them, a DPoP-bound token is rejected as Bearer.
- A failed exchange throws an error with `err.code === 'token_for_connection_error'`. `err.statusCode` 401 usually means the user hasn't connected the account: map it to a 4xx. Any other status, or none (network failure, missing client credentials), is a server-side failure: map it to 502. Never a crash. api-js doesn't re-export the error class, so match on `err.code`.
- An `ApiClient` configured with `domains` only can't exchange. Pass a single `domain` along with `clientId` and `clientSecret`.
- The method doesn't cache. Reuse the token until `expiresAt` (Unix seconds).

Tenant setup (grant types, refresh-token rotation, Custom API Client, My Account API and MRRT policy, connection settings), the exchange protocol values, and Token Vault error codes are SDK-independent and covered by the Auth0 agent skill's Token Vault reference.
