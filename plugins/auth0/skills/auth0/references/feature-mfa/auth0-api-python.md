---
name: mfa
description: Use when gating a Python API endpoint on an MFA step-up scope with auth0-api-python — rejecting tokens that lack the scope with a 403.
---

# auth0-api-python — MFA

**Minimum version:** `auth0-api-python>=1.0.0b10` (pre-release only; install with `--pre`).

This is a resource server; it doesn't run MFA. The tenant issues the step-up scope (e.g. `transfer:funds`) only after MFA, so the API enforces it by rejecting a token that lacks it with a 403, keeping the existing scopes on the route.

- `client = ApiClient(ApiClientOptions(domain=..., audience=...))` (from `auth0_api_python`); `claims = await client.verify_request(headers)`, then split `claims["scope"]` and require `transfer:funds`; return 403 if missing. Take `domain` and `audience` from env vars.
- `required_claims` checks only that a key is present, not scope values; don't use it for scopes.

```python
scopes = claims.get("scope", "").split()
if "transfer:funds" not in scopes:
    raise HTTPException(status_code=403, detail="insufficient_scope")
```

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
