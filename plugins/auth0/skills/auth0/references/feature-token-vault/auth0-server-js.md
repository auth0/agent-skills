---
name: token-vault
description: Use when adding Token Vault (Connected Accounts / calling third-party APIs with the user's connection token) to an app built with @auth0/auth0-server-js — exchanging the session's refresh token for the provider token.
metadata:
  library_version: 1.18.0
---

# @auth0/auth0-server-js — Token Vault

**Minimum version:** 1.0.0 (`getAccessTokenForConnection`); `statusCode` on its error needs 1.13.0; the `subjectTokenType` option needs 1.18.0.

`ServerClient#getAccessTokenForConnection` does the refresh-token exchange using the refresh token in the user's session. server-js has no Connected Accounts methods, so the user must already have connected the account.

## Get the provider token

```ts
// `auth0` is your existing ServerClient; pass the same storeOptions shape the rest of the app uses.
app.get('/api/calendar', async (req, res, next) => {
  try {
    const { accessToken: googleToken } = await auth0.getAccessTokenForConnection(
      { connection: 'google-oauth2' },
      { request: req, response: res }, // the store must be able to read and write the session
    );
    res.json({ ok: true }); // call Google server-side with googleToken; return only the data
  } catch (err) {
    const e = err as { code?: string; statusCode?: number };
    if (e.code === 'token_for_connection_error') {
      // e.statusCode undefined -> no refresh token in the session: log in again
      // e.statusCode 401       -> usually no connected account for the connection (or none matching `loginHint`): have the user connect it (logging in again won't fix it)
    }
    next(err);
  }
});
```

## Gotchas

- The default login scope includes `offline_access`. If you set `authorizationParams.scope`, include `offline_access` yourself, or the session has no refresh token.
- `subjectTokenType: 'urn:ietf:params:oauth:token-type:access_token'` (1.18.0+) exchanges the session's valid access token for the configured audience instead of the refresh token, so no refresh token is needed. Auth0 accepts it only when the configured client is the one linked to that token's API; otherwise it answers with `invalid_request`.
- The error class isn't exported from server-js: check `err.code === 'token_for_connection_error'`, not `err.name` (which is `'TokenForConnectionErrorCode'`).
- The return value is a `ConnectionTokenSet` object (`accessToken`, `expiresAt` in seconds), not a string.
- Before 1.18.0 the session cache matches a token by `connection` only, so a call with a different `loginHint` can return another account's cached token and the provider call runs as the wrong account. `loginHint` doesn't prevent this. For several accounts on one connection, use 1.18.0+, which keys the cache by `connection` and `loginHint`.

Tenant setup (grant types, refresh-token rotation, Custom API Client, My Account API and MRRT policy, connection settings), the exchange protocol values, and Token Vault error codes are SDK-independent and not covered here.
