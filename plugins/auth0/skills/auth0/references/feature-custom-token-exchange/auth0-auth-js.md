---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to server code built with @auth0/auth0-auth-js — AuthClient token exchange without a session.
metadata:
  library_version: 1.19.0
---

# @auth0/auth0-auth-js — Custom Token Exchange

**Minimum version:** 1.2.0.

`AuthClient` is a confidential client and returns tokens only; it has no session. Options are camelCase.

```ts
import { AuthClient } from '@auth0/auth0-auth-js';

const authClient = new AuthClient({
  domain: process.env.AUTH0_DOMAIN!,
  clientId: process.env.AUTH0_CLIENT_ID!,
  clientSecret: process.env.AUTH0_CLIENT_SECRET!,
});

async function exchange(externalToken: string) {
  const tokens = await authClient.exchangeToken({
    subjectToken: externalToken,
    subjectTokenType: 'urn:acme:legacy-token',
    audience: 'https://api.example.com',
  });
  return tokens.accessToken; // exchange failures throw TokenExchangeError; no client authentication (`clientSecret`, `clientAssertionSigningKey` or `useMtls`) throws MissingClientAuthError
}
```

## Gotchas

- No `connection` key at all, not even `connection: undefined`: its presence turns `exchangeToken` into a Token Vault exchange. The deprecated `getTokenForConnection` is Token Vault only.
- From 1.19.0 the SDK rejects a `subjectTokenType` that isn't an absolute URI (`urn:...`, `https://...`) with `TokenExchangeError` before any request, so a bare name like `'legacy-token'` never reaches Auth0.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), Auth0's `subject_token_type` rules, and CTE error codes are SDK-independent and not covered here.
