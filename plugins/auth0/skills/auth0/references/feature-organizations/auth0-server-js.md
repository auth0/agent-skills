---
name: organizations
description: Use when adding Auth0 Organizations to a web app built with @auth0/auth0-server-js — org login, accepting invitation links, and reading/enforcing org_id.
metadata:
  library_version: 1.18.0
---

# @auth0/auth0-server-js — Organizations

**Minimum version:** 1.9.0. An `invitation` without an `organization` needs 1.18.0: at 1.17.0 `startInteractiveLogin` throws `InvalidConfigurationError` ("organization is required when invitation is provided.").

`ServerClient` takes `organization` and `invitation` as options on `startInteractiveLogin`.

```ts
import { OrganizationValidationError } from '@auth0/auth0-server-js';
// optional client default: new ServerClient({ ..., organization: 'org_abc123' }) — a per-login value overrides it

// `organization`: an organization ID (`org_…`) or name. `invitation`: the invitation ticket, optional.
const url = await serverClient.startInteractiveLogin({ organization, invitation }, storeOptions);

try {
  await serverClient.completeInteractiveLogin(callbackUrl /* URL */, storeOptions);
} catch (e) {
  if (!(e instanceof OrganizationValidationError)) throw e;
  // org claim mismatch: no session was saved. Reject and return; getUser() would still return any earlier session
}
// Whether getUser() sees the new session on the callback request depends on your CookieHandler: the stores read the session
// through it, and its contract (documented after 1.18.0) is that a read sees earlier writes of the same request.
// If yours doesn't, read it on a later request.
const orgId = (await serverClient.getUser(storeOptions))?.org_id;
```

## Gotchas

- A blank or whitespace-only `organization` makes `startInteractiveLogin` throw `OrganizationValidationError` before the redirect, so the `try`/`catch` around `completeInteractiveLogin` doesn't cover it.
- `completeInteractiveLogin` checks the ID token against the requested organization: a value starting with `org_` must equal `org_id` exactly (case-sensitive); any other value is matched case-insensitively against `org_name`. A missing or non-string claim throws `OrganizationValidationError`, so an organization name only validates when the ID token carries `org_name`. No check runs when no ID token is returned.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and not covered here.
