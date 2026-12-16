---
name: organizations
description: Use when adding Auth0 Organizations to an Express app built with express-openid-connect — org login, accepting invitation links, and reading org_id.
---

# express-openid-connect — Organizations

**Minimum version:** 2.0.0 (per-call `authorizationParams` on `res.oidc.login`).

Disable the built-in login route and call `res.oidc.login` with per-call `authorizationParams`, which override the config.

```js
// authRequired: false so an unauthenticated /login reaches the handler below (see Gotchas)
app.use(auth({ /* existing config */ authRequired: false, routes: { login: false } }));

app.get('/login', (req, res) => {
  const { invitation, organization } = req.query;
  res.oidc.login({
    returnTo: '/',
    authorizationParams: invitation && organization ? { invitation, organization } : { organization: 'org_abc123' },
  });
});

const orgId = req.oidc.user?.org_id; // or req.oidc.idTokenClaims?.org_id
```

## Gotchas

- With the default `authRequired: true`, the auth middleware intercepts an unauthenticated `/login` and calls `res.oidc.login()` with no per-call params before your handler runs, dropping the invitation params. `authRequired: false` fixes that but leaves every route public, so add `requiresAuth()` to each private route the app had protected.
- No built-in `org_id` check. If you pin orgs, verify `org_id` in `afterCallback`.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
