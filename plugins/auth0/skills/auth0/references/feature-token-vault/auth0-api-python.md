---
name: token-vault
description: Use when adding Token Vault (Connected Accounts / calling third-party APIs with the user's connection token) to an app built with auth0-api-python — a backend API that verifies the caller's access token, then exchanges it for the provider token.
---

# auth0-api-python — Token Vault

**Minimum version:** 1.0.0b5 (`ApiClient.get_access_token_for_connection`).

The backend API runs the access-token exchange as the Custom API Client linked to this API. It has no Connected Accounts methods, so the user must have connected the account already.

## Verify, then exchange

```python
import os
from auth0_api_python import ApiClient, ApiClientOptions
from auth0_api_python.errors import ApiError

api_client = ApiClient(ApiClientOptions(
    domain=os.environ["AUTH0_DOMAIN"],
    audience=os.environ["AUTH0_AUDIENCE"],
    client_id=os.environ["AUTH0_CLIENT_ID"],          # the Custom API Client linked to this API
    client_secret=os.environ["AUTH0_CLIENT_SECRET"],
))

async def get_google_token(request):  # request: your framework's request object
    # Verifies the token, and the DPoP proof + binding when the scheme is DPoP
    await api_client.verify_request(dict(request.headers), http_method=request.method, http_url=str(request.url))
    access_token = request.headers["authorization"].split(None, 1)[1]

    try:
        result = await api_client.get_access_token_for_connection(
            {"connection": "google-oauth2", "access_token": access_token}
        )
        return result["access_token"]  # dict: also "expires_at", "scope"
    except ApiError as e:
        ...  # e.status_code 401 from Auth0 -> user hasn't connected the account
        raise
```

## Gotchas

- Use `verify_request`, not `verify_access_token`. Only `verify_request` checks the DPoP binding (`cnf.jkt`) and proof, so `verify_access_token` would let a DPoP-bound token through without its proof.
- `GetAccessTokenForConnectionError` means `client_id` or `client_secret` is not configured. It is raised at call time, not construction.

Tenant setup (grant types, refresh-token rotation, Custom API Client, My Account API and MRRT policy, connection settings), the exchange protocol values, and Token Vault error codes are SDK-independent and covered by the Auth0 agent skill's Token Vault reference.
