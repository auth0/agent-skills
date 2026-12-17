---
name: token-vault
description: Use when adding Token Vault (Connected Accounts / calling third-party APIs with the user's connection token) to an app built with auth0-server-python — connecting an account and getting the provider token with the session's refresh token.
---

# auth0-server-python — Token Vault

**Minimum version:** 1.0.0b6 (`start_connect_account` / `complete_connect_account`; `get_access_token_for_connection` is older).

A web app with a session connects the user's account through the My Account API, then exchanges the session's refresh token for the provider token.

## Connect an account and get its token

```python
from auth0_server_python.auth_server.server_client import ServerClient
from auth0_server_python.auth_types import ConnectAccountOptions
from auth0_server_python.error import AccessTokenForConnectionError

server_client = ServerClient(
    domain=..., client_id=..., client_secret=..., secret=...,  # from env
    redirect_uri=..., state_store=..., transaction_store=...,
    authorization_params={"scope": "openid profile email offline_access"},  # no default scope
)

async def connect_route(request, response):  # redirect the browser to the returned URL
    return await server_client.start_connect_account(
        ConnectAccountOptions(
            connection="google-oauth2",
            scopes=["openid", "profile", "https://www.googleapis.com/auth/calendar.readonly"],
        ),
        store_options={"request": request, "response": response},
    )

async def connect_callback(request, response):  # ?connect_code=...&state=...
    result = await server_client.complete_connect_account(
        url=str(request.url), store_options={"request": request, "response": response}
    )
    return result  # result.connection, result.scopes, result.app_state

async def google_token(request, response) -> str:  # server-side only
    try:
        return await server_client.get_access_token_for_connection(
            {"connection": "google-oauth2"}, store_options={"request": request, "response": response}
        )
    except AccessTokenForConnectionError as e:
        if e.code == "api_error":          # Auth0 rejected the exchange: usually not connected -> connect flow
            ...
        elif e.code == "retrieval_error":  # network/metadata failure -> retry or 502, not reconnect
            ...
        else:                              # missing_refresh_token / missing_session_domain / domain_mismatch -> log in again
            ...
        raise
```

## Gotchas

- Call these SDK methods; never POST to `/me/v1/connected-accounts/*` or `/oauth/token` yourself, and don't exchange an access token: `get_access_token_for_connection` uses the session's refresh token.
- The SDK sets no default login scope, so pass `offline_access` explicitly, in `authorization_params` or per login. Without it there is no refresh token and both connecting and the exchange fail.
- `get_access_token_for_connection` takes a plain dict (not an options class) and returns the provider access token as a `str`.
- Login and connect callbacks can share a URL: `connect_code` means `complete_connect_account`, `code` means `complete_interactive_login`.
- Several accounts on one connection: the session cache matches on `connection` only and ignores `login_hint`, so a second account can get the first account's cached token. Don't rely on it for multiple accounts per connection.
- The SDK's Connected Accounts calls send a Bearer token, so the My Account API must not be set to require DPoP.

Tenant setup (grant types, refresh-token rotation, Custom API Client, My Account API and MRRT policy, connection settings), the exchange protocol values, and Token Vault error codes are SDK-independent and covered by the Auth0 agent skill's Token Vault reference.
