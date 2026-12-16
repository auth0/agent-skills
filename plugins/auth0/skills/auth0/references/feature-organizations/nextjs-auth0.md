---
name: organizations
description: Use when adding Auth0 Organizations to a Next.js app built with @auth0/nextjs-auth0 — org login, accepting invitation links, and reading org_id.
---

# @auth0/nextjs-auth0 — Organizations

**Minimum version:** 4.0.0.

Read `node_modules/@auth0/nextjs-auth0/skills/organizations/SKILL.md` from the installed package first (shipped from 4.31.1). If it is absent (older installed version), read the same path at the matching GitHub release tag of auth0/nextjs-auth0.

## If the package guidance is unavailable

- Default org: `new Auth0Client({ authorizationParameters: { organization: 'org_abc123' } })` (from `@auth0/nextjs-auth0/server`). Per login: `/auth/login?organization=…&invitation=…`; these query params are forwarded to `/authorize` and override the client default.
- Invitations: the Application Login URI route redirects to `/auth/login?invitation=…&organization=…`, forwarding the link's own `organization`.
- `session.user.org_id` is available by default (`const session = await auth0.getSession()`). `org_name` is dropped from the session unless a `beforeSessionSaved` hook keeps it.
- The SDK reads no organization env var. If you want one, define your own and pass it into `authorizationParameters`.

## Gotchas

- The SDK does not check the returned `org_id` against the requested org. If the app serves only known orgs, check `session.user.org_id` yourself.
- In `beforeSessionSaved`, `session.user` already holds every ID-token claim, including `org_name`; keep it from there (`beforeSessionSaved: async (session) => session` keeps all claims). Never decode `idToken`.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
