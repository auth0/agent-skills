---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to a server app built with @auth0/auth0-server-js — establishing a session from the exchanged token, or getting tokens without a session.
---

# @auth0/auth0-server-js — Custom Token Exchange

**Minimum version:** 1.6.0.

Options are camelCase. `loginWithCustomTokenExchange` writes the session to the StateStore; `customTokenExchange` returns tokens only, with no StateStore read or write.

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

Tenant setup (client enablement, the Custom Token Exchange Action and profile), `subject_token_type` rules, and CTE error codes are SDK-independent and covered by the Auth0 agent skill's Custom Token Exchange reference.
