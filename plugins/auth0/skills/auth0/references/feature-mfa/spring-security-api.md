---
name: mfa
description: Use when gating a Spring Boot resource-server endpoint on an MFA step-up scope — rejecting tokens that lack the scope with a 403.
---

# Spring Security (resource server) — MFA

**Minimum version:** Spring Boot 3.3.x / Spring Security 6 (`spring-boot-starter-oauth2-resource-server`).

This is a resource server; it doesn't run MFA. The tenant issues the step-up scope (e.g. `transfer:funds`) only after MFA, so the API enforces it by rejecting a token that lacks it with a 403, keeping the existing scopes on the route.

- Use `hasAuthority("SCOPE_transfer:funds")`, not `hasRole`. Require both scopes with `.access(allOf(hasAuthority("SCOPE_write:transfers"), hasAuthority("SCOPE_transfer:funds")))` in the `SecurityFilterChain`, statically importing `AuthorizationManagers.allOf` and `AuthorityAuthorizationManager.hasAuthority`, or the equivalent `@PreAuthorize("hasAuthority('SCOPE_write:transfers') and hasAuthority('SCOPE_transfer:funds')")`.
- The legacy `auth0-spring-security-api` is removed in Security 6; don't use it.
- Set `issuer-uri` and `audiences` in `application.yml`.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
