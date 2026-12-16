---
name: organizations
description: Use when adding Auth0 Organizations to a browser SPA built with @auth0/auth0-spa-js — org login, accepting invitation links, and reading org_id.
---

# @auth0/auth0-spa-js — Organizations

**Minimum version:** 2.0.0.

Pass `organization` and `invitation` inside `authorizationParams`; the invitation route forwards the link's own `organization`.

```js
const auth0 = await createAuth0Client({ domain, clientId, authorizationParams: { redirect_uri: window.location.origin } });

// login route (starts the redirect; nothing after it runs on this page load)
const params = new URLSearchParams(window.location.search);
const invitation = params.get('invitation');
const organization = params.get('organization');
await auth0.loginWithRedirect({
  authorizationParams: invitation && organization ? { organization, invitation } : { organization: 'org_abc123' },
});

// redirect_uri page, when Auth0 returns with ?code=&state= (the app's existing callback handling)
await auth0.handleRedirectCallback();
const orgId = (await auth0.getUser())?.org_id;
```

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
