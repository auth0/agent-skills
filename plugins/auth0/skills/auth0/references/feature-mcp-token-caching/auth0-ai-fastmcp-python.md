# Token Caching with auth0-ai-fastmcp (Python)

Framework-specific surface only. The cache key, the scope-matching modes and the scope re-check are in the hub. The store interface, expiry, store errors, `non_strict` and the Redis store are the same as for `auth0-ai-mcp`, so the hub sends you to the `auth0-ai-mcp` (Python) caching leaf for them.

---

## Turn caching on

To turn caching on, pass a concrete `AbstractTokenStore` implementation to `Auth0FastMCPOptions` as `token_store`.

```python
import os

from auth0_ai_fastmcp import Auth0FastMCP, Auth0FastMCPOptions

# store is your AbstractTokenStore implementation, domain and resource_url are your tenant and server values.
auth0 = Auth0FastMCP(Auth0FastMCPOptions(
    domain=domain, resource_url=resource_url,
    client_id=os.environ["OBO_CLIENT_ID"], client_secret=os.environ["OBO_CLIENT_SECRET"],
    token_store=store,
    scope_matching="strict",
))
```
