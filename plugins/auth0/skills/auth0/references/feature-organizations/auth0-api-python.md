---
name: organizations
description: Use when enforcing Auth0 Organizations on an API built with auth0-api-python — verifying access tokens and requiring or restricting org_id.
---

# auth0-api-python — Organizations

**Minimum version:** 1.0.0b11 for `organization_policy` (pre-release; install with `--pre`). On older versions, call `verify_access_token` and compare `claims["org_id"]` yourself.

`required_claims=["org_id"]` only checks that the claim is present, not its value; the organization policy checks both.

```python
import os
from auth0_api_python import ApiClient, ApiClientOptions, MissingOrganizationError, OrganizationNotAllowedError

org_api = ApiClient(ApiClientOptions(
    domain=os.environ["AUTH0_DOMAIN"],
    audience=os.environ["AUTH0_AUDIENCE"],
    organization_policy="required",
    organization_id=["org_abc123"],  # org IDs, not names; omit to accept any org
))

claims = await org_api.verify_access_token(access_token)  # raises MissingOrganizationError / OrganizationNotAllowedError
org_id = claims["org_id"]
```

## Gotchas

- The policy applies to every verify call on that client. Use a separate `ApiClient` for org-restricted routes, or check `claims.get("org_id")` in the route.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
