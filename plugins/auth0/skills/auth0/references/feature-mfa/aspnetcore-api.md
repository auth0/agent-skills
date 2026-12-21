---
name: mfa
description: Use when gating an ASP.NET Core API endpoint on an MFA step-up scope with Auth0.AspNetCore.Authentication.Api — rejecting tokens that lack the scope with a 403.
---

# ASP.NET Core API (Auth0.AspNetCore.Authentication.Api) — MFA

**Minimum version:** `Auth0.AspNetCore.Authentication.Api` 1.0.1.

This is a resource server; it doesn't run MFA. The tenant issues the step-up scope (e.g. `transfer:funds`) only after MFA, so the API enforces it by rejecting a token that lacks it with a 403, keeping the existing scopes on the route.

- Use `Auth0.AspNetCore.Authentication.Api` (`AddAuth0ApiAuthentication` with `options.Domain` / `options.Audience`), not the web-app package. Read both from `appsettings.json`.
- Register one `HasScopeRequirement` policy per scope (including `transfer:funds`) and `HasScopeHandler` as an `IAuthorizationHandler` singleton; enforce through the authorization pipeline, not by splitting the scope string in the endpoint.
- Chaining `.RequireAuthorization("write:transfers").RequireAuthorization("transfer:funds")` requires both.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
