---
name: mfa
description: Use when gating a Go API route on an MFA step-up scope with go-jwt-middleware — rejecting tokens that lack the scope with a 403.
---

# go-jwt-middleware — MFA

**Minimum version:** `github.com/auth0/go-jwt-middleware/v2` v2.2.1.

This is a resource server; it doesn't run MFA. The tenant issues the step-up scope (e.g. `transfer:funds`) only after MFA, so the API enforces it by rejecting a token that lacks it with a 403, keeping the existing scopes on the route.

- Use the `/v2` module; the bare path is deprecated v1.
- Write a `requireScope(scope, next)` wrapper that reads `*validator.ValidatedClaims` from `jwtmiddleware.ContextKey{}`, checks the space-delimited `scope` on your `validator.CustomClaims` type (registered with `validator.WithCustomClaims`), and returns 403 `insufficient_scope` when missing. Chain it inside `middleware.CheckJWT`; never re-parse the `Authorization` header.
- Read the issuer domain and audience from env vars, not source.

```go
mux.Handle("POST /api/transfers", middleware.CheckJWT(
	requireScope("write:transfers",
		requireScope("transfer:funds", http.HandlerFunc(transferHandler)))))
```

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
