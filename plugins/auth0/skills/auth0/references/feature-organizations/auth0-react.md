---
name: organizations
description: Use when adding Auth0 Organizations to a React app built with @auth0/auth0-react — org login, accepting invitation links, and reading org_id.
---

# @auth0/auth0-react — Organizations

**Minimum version:** 2.0.0.

Pass `organization` and `invitation` inside `authorizationParams`; the invitation route forwards the link's own `organization`.

```tsx
const { loginWithRedirect, user } = useAuth0();

const params = new URLSearchParams(window.location.search);
const invitation = params.get('invitation');
const organization = params.get('organization');
await loginWithRedirect({
  authorizationParams: invitation && organization ? { organization, invitation } : { organization: 'org_abc123' },
});

const orgId = user?.org_id;
```

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
