---
name: organizations
description: Use when adding Auth0 Organizations to a web app built with @auth0/auth0-server-js — org login, accepting invitation links, and reading/enforcing org_id.
---

# @auth0/auth0-server-js — Organizations

**Minimum version:** 1.9.0.

`ServerClient` takes `organization` and `invitation` as options on `startInteractiveLogin`.

```ts
import { OrganizationValidationError } from '@auth0/auth0-server-js';
// optional client default: new ServerClient({ ..., organization: 'org_abc123' }) — a per-login value overrides it

const url = await serverClient.startInteractiveLogin(
  invitation && organization ? { organization, invitation } : { organization: 'org_abc123' },
  storeOptions,
);

try {
  await serverClient.completeInteractiveLogin(callbackUrl /* URL */, storeOptions);
} catch (e) {
  if (!(e instanceof OrganizationValidationError)) throw e;
  // org claim mismatch: no session was saved. Reject and return; getUser() would still return any earlier session
}
// getUser() reads the request's session, so on the callback request it can't see the new one. Read it on a later request.
const orgId = (await serverClient.getUser(storeOptions))?.org_id;
```

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
