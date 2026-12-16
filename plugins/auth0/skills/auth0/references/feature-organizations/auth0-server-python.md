---
name: organizations
description: Use when adding Auth0 Organizations to a Python web app built with auth0-server-python — org login, accepting invitation links, and reading/enforcing org_id.
---

# auth0-server-python — Organizations

**Minimum version:** 1.0.0b11.

`store_options` is `{"request": request, "response": response}`.

```python
from auth0_server_python.auth_types import StartInteractiveLoginOptions
from auth0_server_python.error import OrganizationTokenValidationError

# login route: invitation/organization come from the request query string
url = await server_client.start_interactive_login(
    StartInteractiveLoginOptions(organization=organization, invitation=invitation)
    if invitation and organization
    else StartInteractiveLoginOptions(organization="org_abc123"),
    store_options=store_options,
)

# callback route
try:
    result = await server_client.complete_interactive_login(str(request.url), store_options=store_options)
except OrganizationTokenValidationError:
    ...  # returned org_id/org_name did not match: reject and return

# In this request, get_user() can't see the session just created (the store reads the request's cookies); use the result.
org_id = (result["state_data"].get("user") or {}).get("org_id")
# In later requests: (await server_client.get_user(store_options=store_options) or {}).get("org_id")
```

## Gotchas

- Pass a `StartInteractiveLoginOptions`, never a dict. A dict fails at runtime with `AttributeError`.
- Use the typed `organization=` field. An org inside `authorization_params={"organization": ...}` is not validated on return, and a client-level `organization` replaces it.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
