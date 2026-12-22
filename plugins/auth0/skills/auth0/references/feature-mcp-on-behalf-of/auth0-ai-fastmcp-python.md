# On-Behalf-Of with auth0-ai-fastmcp (Python)

Framework-specific surface only. The tenant setup and the common issues are in the hub. `client_id` and `client_secret` of the OBO client go on `Auth0FastMCPOptions`.

---

## Call the exchange in a tool

Inside a tool, get the request-scoped client with `require_caller_mcp_client()` and call `get_token_on_behalf_of` on it, once per downstream service.

```python
@mcp.tool
@with_required_scopes("tool:cancel_and_refund_order")
async def cancel_and_refund_order(order_id: str, amount: str) -> str:
    auth0 = require_caller_mcp_client()
    orders_token = await auth0.get_token_on_behalf_of(audience=ORDERS_AUDIENCE, scope="cancel:orders")
    payments_token = await auth0.get_token_on_behalf_of(audience=PAYMENTS_AUDIENCE, scope="refund:payments")
    ...
```

The signature, the returned `TokenSet`, `DownscopedTokenError` and `GetTokenByExchangeProfileError`, the `scope` rules and caching behave the same as for `auth0-ai-mcp`, so the hub sends you to the `auth0-ai-mcp` (Python) On-Behalf-Of leaf for them. Here, caching is turned on with `token_store` on `Auth0FastMCPOptions`.

---

## Org mode (optional)

Organization policy is set with the `organization_policy` field on `Auth0FastMCPOptions`.

- `"allow"` (the default) accepts tokens whether or not they carry an `org_id` claim.
- `"required"` needs the token to carry an `org_id` claim, and tokens without one are rejected with a `401`. When `organization_id` is also set, only tokens from the specified organization (or one of the specified organizations) are accepted.

`organization_id` takes a single string or a list of strings.

```python
import os

from auth0_ai_fastmcp import Auth0FastMCP, Auth0FastMCPOptions

auth0 = Auth0FastMCP(Auth0FastMCPOptions(
    domain="your-tenant.auth0.com",
    resource_url="https://your-mcp-server",
    client_id=os.environ["OBO_CLIENT_ID"],
    client_secret=os.environ["OBO_CLIENT_SECRET"],
    organization_policy="required",
    organization_id="org_abc",
))
```

To accept tokens from multiple organizations:

```python
auth0 = Auth0FastMCP(Auth0FastMCPOptions(
    domain="your-tenant.auth0.com",
    resource_url="https://your-mcp-server",
    client_id=os.environ["OBO_CLIENT_ID"],
    client_secret=os.environ["OBO_CLIENT_SECRET"],
    organization_policy="required",
    organization_id=["org_abc", "org_xyz"],
))
```

Once a token passes verification, `principal.org_id` holds the organization from the token's `org_id` claim. It is `None` for tokens that carry no Organization.
