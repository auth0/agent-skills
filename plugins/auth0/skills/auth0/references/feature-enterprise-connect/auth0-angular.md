# @auth0/auth0-angular — Enterprise Connect

**Minimum version:** `2.12.0`.

The Angular calls for Enterprise Connect ship with the SDK. Open
`node_modules/@auth0/auth0-angular/skills/enterprise-connect/SKILL.md` and
implement from it. That file is the per-SDK file for Angular, so reading it is
not the `node_modules` lookup the shared reference tells you to skip. It covers
the `enterpriseConnect` flag, `isFederatedDomain` plus `loginWithRedirect` with
`login_hint`, the return from Auth0, `org_id` validation, and federated logout.
It builds on `node_modules/@auth0/auth0-angular/skills/SKILL.md`, which holds
the SDK wiring and gotchas.

If that file doesn't exist (SDK versions that don't ship it yet), fetch
https://raw.githubusercontent.com/auth0/auth0-angular/main/skills/enterprise-connect/SKILL.md
instead.
