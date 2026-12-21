---
name: enterprise-connect
description: Use when adding Enterprise Connect (customer-IdP SSO by email domain) to a Python app built with auth0-server-python — work-email login, callback and federated logout.
---

# auth0-server-python — Enterprise Connect

**Minimum version:** 1.0.0b17

`ServerClient(enterprise_connect=True)` runs discovery then login and keeps no Auth0 session. The app creates its own session from the callback result. Pass the same response object you return to the browser in `store_options`.

## Flow

```python
import os
from auth0_server_python.auth_server import ServerClient
from auth0_server_python.auth_types import StartEnterpriseLoginOptions, LogoutOptions

auth0 = ServerClient(
    domain=os.environ["AUTH0_DOMAIN"],
    client_id=os.environ["AUTH0_CLIENT_ID"],          # the B2B Integration's
    client_secret=os.environ["AUTH0_CLIENT_SECRET"],
    secret=os.environ["AUTH0_SECRET"],
    redirect_uri=f"{os.environ['APP_BASE_URL']}/auth/callback",
    transaction_store=transaction_store,               # the app's TransactionStore (required); no state_store
    enterprise_connect=True,                           # constructor argument
    authorization_params={"scope": "openid profile email"},
)

async def start_login(request, response, email: str):
    store_options = {"request": request, "response": response}  # the same response you return
    url = await auth0.start_enterprise_login(
        StartEnterpriseLoginOptions(email=email, app_state={"return_to": "/dashboard"}), store_options=store_options)
    # None: not federated -> the app's existing login. Empty/malformed email raises
    # MissingRequiredArgumentError / InvalidArgumentError (auth0_server_python.error).
    return url

async def callback(request, response) -> str:  # returns the path to redirect to
    result = await auth0.complete_interactive_login(
        str(request.url), store_options={"request": request, "response": response})
    user = result["user"]  # dict: user["sub"], user.get("email"), user.get("org_id"); create the app's own session
    return (result.get("app_state") or {}).get("return_to", "/dashboard")  # app_state is in the result only when passed at start; keep it a fixed same-origin path

async def logout(request, response) -> str:  # enterprise sessions; clear the app session first
    return await auth0.logout(
        LogoutOptions(return_to=f"{os.environ['APP_BASE_URL']}/login", federated=True),
        store_options={"request": request, "response": response})
```

## Gotchas

- `LogoutOptions.federated` defaults to `False`. Pass `federated=True`, or the enterprise IdP session survives.
- `get_session()`, `get_user()` and `get_access_token()` raise `EnterpriseConnectError` (`enterprise_connect_not_supported`); use the app's own session.

Tenant setup (the B2B Integration, Local Resource Discovery, organizations and SSO tickets), the shared flow and logout rules, and the protocol values (`login_hint`, `org_id`, `federated`) are SDK-independent and covered by the Auth0 agent skill's Enterprise Connect reference.
