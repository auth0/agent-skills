---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to an app built with @auth0/auth0-spa-js — signing the user in with the exchanged token, or getting tokens without changing the session.
---

# @auth0/auth0-spa-js — Custom Token Exchange

**Minimum version:** 2.14.0 (`loginWithCustomTokenExchange`); 2.20.0 for the session-free `customTokenExchange`.

Options are snake_case. `loginWithCustomTokenExchange` stores the tokens and session like a login does.

```js
// `auth0` is the app's existing client from createAuth0Client()
async function signInWithPartnerToken(externalToken) {
  await auth0.loginWithCustomTokenExchange({
    subject_token: externalToken,                 // raw token
    subject_token_type: 'urn:acme:legacy-token',  // must match the tenant profile
    audience: 'https://api.example.com',          // optional; defaults to the client's audience
    scope: 'openid profile email',
  });
  return auth0.getUser();                         // signed in
}
// Tokens only, no session change (2.20.0+): auth0.customTokenExchange({ ...same options })
```

## Gotchas

- Use `loginWithCustomTokenExchange` / `customTokenExchange`, not the deprecated `exchangeToken` alias.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), `subject_token_type` rules, and CTE error codes are SDK-independent and covered by the Auth0 agent skill's Custom Token Exchange reference.
