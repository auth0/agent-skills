---
name: organizations
description: Use when adding Auth0 Organizations to an Angular app built with @auth0/auth0-angular — org login, accepting invitation links, and reading org_id.
---

# @auth0/auth0-angular — Organizations

**Minimum version:** 2.0.0.

Pass `organization` and `invitation` inside `authorizationParams`; the invitation route forwards the link's own `organization`.

```ts
// provideAuth0({ ..., authorizationParams: { organization: 'org_abc123' } }) or AuthModule.forRoot({...}) sets a default; a per-call value overrides it
this.auth.loginWithRedirect({
  authorizationParams: invitation && organization ? { organization, invitation } : { organization: 'org_abc123' },
});
this.auth.user$.subscribe((user) => { const orgId = user?.org_id; });
```

## Gotchas

- Read `invitation` and `organization` from the query string (`URLSearchParams` or `ActivatedRoute.snapshot.queryParamMap`), not route params (`snapshot.params`).

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
