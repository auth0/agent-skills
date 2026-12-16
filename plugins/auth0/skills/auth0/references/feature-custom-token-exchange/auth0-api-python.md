---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to an API built with auth0-api-python — exchanging a partner token server-side by exchange profile.
---

# auth0-api-python — Custom Token Exchange

**Minimum version:** 1.0.0b6.

Server-side, async. `ApiClientOptions` needs `client_id` and `client_secret` for this method.

```python
from auth0_api_python import ApiError, GetTokenByExchangeProfileError

# `api_client` is the app's ApiClient
async def exchange(partner_token: str):
    try:
        result = await api_client.get_token_by_exchange_profile(
            subject_token=partner_token,                    # raw, no "Bearer "
            subject_token_type="urn:acme:legacy-token",
            audience="https://downstream.example.com",
        )
    except (GetTokenByExchangeProfileError, ApiError):
        return 400, {"error": "exchange_failed"}
    return 200, {"access_token": result["access_token"]}
```

## Gotchas

- Return only `result["access_token"]` to the caller. The dict can also carry `id_token` and `refresh_token`.
- Use `get_token_by_exchange_profile` for CTE. `get_token_on_behalf_of` hardcodes IETF access-token types and can't carry your `subject_token_type`.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), `subject_token_type` rules, and CTE error codes are SDK-independent and covered by the Auth0 agent skill's Custom Token Exchange reference.
