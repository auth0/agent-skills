---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to a server app built with @auth0/auth0-server-js — establishing a session from the exchanged token, or getting tokens without a session.
metadata:
  library_version: 1.18.0
---

# @auth0/auth0-server-js — Custom Token Exchange

**Minimum version:** 1.6.0.

Options are camelCase. `loginWithCustomTokenExchange` writes the session to the StateStore and returns only `{ authorizationDetails }`; `customTokenExchange` returns the raw `TokenResponse` only, with no StateStore read or write.

```ts
// `serverClient`: the app's ServerClient<StoreOptions>; pass the same storeOptions its login routes pass
async function signInWithPartnerToken(externalToken: string, storeOptions: StoreOptions) {
  await serverClient.loginWithCustomTokenExchange(
    {
      subjectToken: externalToken,
      subjectTokenType: 'urn:acme:legacy-token',
      audience: 'https://api.example.com',
    },
    storeOptions,
  );
  // session written; getUser()/getAccessToken() work.
}
// Tokens only: serverClient.customTokenExchange({ ... }, storeOptions)
```

## Gotchas

- Pass the request's `storeOptions` to `loginWithCustomTokenExchange`, or the session isn't written to that request's store.
- Pass `audience` explicitly. The exchange sends only `options.audience`, with no fallback to the client's `authorizationParams.audience`, and without it the token is stored under the label `'default'`.
- Both methods need client credentials (`clientSecret`, `clientAssertionSigningKey` or mTLS); without them they throw `MissingClientAuthError`.
- `loginWithCustomTokenExchange` doesn't use the client's configured scope. With no `scope` it requests `openid profile email offline_access`; a `scope` you pass only gets `openid` prepended, and `offline_access` is not added.
- The SDK throws `TokenExchangeError` before any request when `subjectTokenType` is blank or not an absolute URI. This is a format check only.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), Auth0's `subject_token_type` rules, and CTE error codes are SDK-independent and not covered here.
