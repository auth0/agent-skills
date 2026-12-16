---
name: organizations
description: Use when enforcing Auth0 Organizations on an Express API built with express-oauth2-jwt-bearer — requiring and reading org_id on validated access tokens.
---

# express-oauth2-jwt-bearer — Organizations

**Minimum version:** 1.0.0.

`auth()` validates the token; gate on `org_id` with the claim helpers. A missing or mismatched claim returns 401 `invalid_token`.

```js
const { auth, claimEquals, claimCheck } = require('express-oauth2-jwt-bearer');
app.use(auth()); // existing ISSUER_BASE_URL / AUDIENCE config

app.get('/api/org/members', claimEquals('org_id', 'org_abc123'), handler);
// several orgs: claimCheck((p) => allowed.has(p.org_id), "Unexpected 'org_id' value")
app.get('/api/org/profile', (req, res) => res.json({ org_id: req.auth.payload.org_id }));
```

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
