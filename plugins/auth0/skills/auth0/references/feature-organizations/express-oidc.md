---
name: organizations
description: Use when adding Auth0 Organizations to an Express app built with express-openid-connect — org login, accepting invitation links, and reading org_id.
---

# express-openid-connect — Organizations

**Minimum version:** 3.0.0.

Disable the built-in login route and call `res.oidc.login` with per-call `authorizationParams`, which override the config.

```js
app.use(auth({ /* existing config */ routes: { login: false } }));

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

- No built-in `org_id` check. If you pin orgs, verify `org_id` in `afterCallback`.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
