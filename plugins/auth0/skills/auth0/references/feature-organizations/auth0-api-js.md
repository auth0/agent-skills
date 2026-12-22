---
name: organizations
description: Use when enforcing Auth0 Organizations on an API built with @auth0/auth0-api-js — verifying access tokens and requiring or restricting org_id.
metadata:
  library_version: 1.8.0
---

# @auth0/auth0-api-js — Organizations

**Minimum version:** 1.7.0 for `organizationPolicy`. On older 1.x, call `verifyAccessToken` and compare `claims.org_id` yourself.

`requiredClaims: ['org_id']` only checks that the claim is present. `organizationPolicy: 'required'` also rejects a blank `org_id`, but it checks the value only against an `organizationId` allowlist. Without one, any org passes, so authorize on `claims.org_id` yourself.

```ts
import { ApiClient, MissingOrganizationError, OrganizationNotAllowedError } from '@auth0/auth0-api-js';

const orgApi = new ApiClient({
  domain: process.env.AUTH0_DOMAIN!,
  audience: process.env.AUTH0_AUDIENCE!,
  organizationPolicy: 'required',
  organizationId: ['org_abc123'], // org IDs, not names; omit to accept any org
});

try {
  const claims = await orgApi.verifyAccessToken({ accessToken });
  const orgId = claims.org_id;
} catch (e) {
  // MissingOrganizationError / OrganizationNotAllowedError
}
```

## Gotchas

- The policy applies to every `verifyAccessToken` call on that `ApiClient`. To restrict only some routes, use a separate client for them or check `claims.org_id` in the route.
- Both errors extend `VerifyAccessTokenError` (401 `invalid_token`). So does `AuthServerUnavailableError` (1.8.0+: 503, empty `headers`, an auth-server outage), so check for it first. Reply with `err.statusCode` and pass `err.headers` through instead of hard-coding 401. If the API contract wants 403 for a wrong org, map `OrganizationNotAllowedError` yourself.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and not covered here.
