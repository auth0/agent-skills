---
name: organizations
description: Use when adding Auth0 Organizations to a custom auth flow built with @auth0/auth0-auth-js — org login, accepting invitation links, and reading/enforcing org_id.
---

# @auth0/auth0-auth-js — Organizations

**Minimum version:** 1.10.0.

`AuthClient` is a stateless low-level client: you build the authorization URL, persist state, and exchange the code yourself.

```ts
import { OrganizationValidationError } from '@auth0/auth0-auth-js';

// login: forward the invite's own org when present
const organization = invitation && inviteOrg ? inviteOrg : 'org_abc123';
const { authorizationUrl, codeVerifier } = await authClient.buildAuthorizationUrl({
  authorizationParams: { /* existing params */ organization, ...(invitation && { invitation }) },
});
// persist codeVerifier AND organization for the callback

// callback: callbackUrl is a URL
try {
  const tokens = await authClient.getTokenByCode(callbackUrl, { codeVerifier, organization });
  const orgId = tokens.claims?.org_id;
} catch (e) {
  if (!(e instanceof OrganizationValidationError)) throw e;
  // org claim missing or mismatched: reject
}
```

## Gotchas

- The client is stateless. The org is validated only if you pass the same `organization` to `getTokenByCode`, so persist it with the verifier, including the invite's org.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
