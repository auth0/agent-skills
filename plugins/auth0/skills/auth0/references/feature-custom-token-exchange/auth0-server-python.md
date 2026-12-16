---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to an app built with auth0-server-python — exchanging a partner token and establishing a session, or exchanging without a session.
---

# auth0-server-python — Custom Token Exchange

**Minimum version:** 1.0.0b8.

Server-only and async. `login_with_custom_token_exchange` exchanges the token and writes the session; `custom_token_exchange` returns the tokens with no session.

```python
from auth0_server_python.auth_types import LoginWithCustomTokenExchangeOptions

# `auth0` is the app's ServerClient
async def sign_in_with_partner_token(partner_token: str, request, response):
    result = await auth0.login_with_custom_token_exchange(
        LoginWithCustomTokenExchangeOptions(
            subject_token=partner_token,                 # raw token
            subject_token_type="urn:acme:legacy-token",
            audience="https://api.example.com",
        ),
        store_options={"request": request, "response": response},
    )
    return result.state_data["user"]
# Tokens only, no session: await auth0.custom_token_exchange(CustomTokenExchangeOptions(...))
```

## Gotchas

- Read the subject token from the request body or `Authorization` header, never the URL query string; query strings end up in access logs.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), `subject_token_type` rules, and CTE error codes are SDK-independent and covered by the Auth0 agent skill's Custom Token Exchange reference.
