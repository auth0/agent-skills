# auth0-ai-fastmcp (Python) errors and fixes

SDK-specific errors only. Tenant setup errors are in the hub.

---

## Every request gets a `503` when Auth0 is down

**Error:** The response is a `503` with `Retry-After: 5` and no `WWW-Authenticate` header, and the log shows `Auth0 could not be reached to verify the token`.

**Fix:** The server could not reach Auth0 to check the token, so it did not call the token bad and sends no login challenge. The client keeps its token and retries after the delay. The JSON-RPC error code is `-32003`. Check that the tenant `domain` is correct and reachable from the server, then retry. The request does not reach a tool.

---

## A valid token still gets a `401`

**Error:** The response is a `401` with `invalid_token` in the `WWW-Authenticate` header, even though the token is signed by your tenant for the right audience.

**Fix:** The server also needs the token to identify the caller. It turns away a token that has no `sub`, no `exp`, or neither an `azp` nor a `client_id` claim. It also turns away a token whose `org_id` is not a string or whose `permissions` claim is not a list of strings. Decode the token and check those claims.

---

## A tool call fails because the token lacks the tool's scope

**Error:** The server raises `InsufficientScopeError`. With the `auth0_ai_fastmcp` import the client sees the plain `Missing one or more required scopes.`, even with `mask_error_details` on. Only the `auth0_ai_mcp` helpers get the `Error calling tool '<name>': ...` prefix or the masking.

**Fix:** A user needs the scope configured for a tool to call it, and `with_required_scopes` raises `InsufficientScopeError` if one is missing. When the user's token lacks the tool's scope, the call is turned away before any downstream token is requested. Make sure the token carries the scope for that tool. See "A new scope never shows up in the token" if the scope is missing from the token. The `scope` claim has to be a space-separated string. A list-typed `scope` claim is read as no scopes, so every scope check fails.

---

## `get_token_on_behalf_of` raises because Auth0 granted fewer scopes

**Error:** The `get_token_on_behalf_of` call raises when Auth0 grants fewer scopes than the tool asked for.

**Fix:** The call raises `DownscopedTokenError` so a tool never quietly runs with too little access. Give the OBO client a grant on that service with exactly the scopes its tools ask for. A cached token is checked the same way every time it is reused.

---

## A tool, resource or prompt fails with `Token exchange failed (<error code>)`

**Error:** The client gets `Token exchange failed (<error code>)`, for example `Token exchange failed (federated_connection_refresh_token_not_found)`.

**Fix:** A tool, resource or prompt let an `ApiError` or `DownscopedTokenError` escape, so the middleware replaced Auth0's message with the error code. The server log has the full error and traceback. To show the user a better message, catch `ApiError` in the handler, check `exc.code`, and raise your own `ToolError` from `fastmcp.exceptions` (`ResourceError` or `PromptError` for a resource or prompt) from it. Do not use the `ToolError` from the `mcp` SDK, because FastMCP masks that one. The middleware leaves that message as it is.

```python
from auth0_ai_mcp import ApiError, DownscopedTokenError, require_caller_mcp_client
from fastmcp.exceptions import ToolError

client = require_caller_mcp_client()
try:
    token = await client.get_token_for_connection(connection="google-oauth2")
except ApiError as exc:
    if exc.code == "federated_connection_refresh_token_not_found":
        raise ToolError("Connect your Google account first") from exc
    raise
except DownscopedTokenError as exc:
    raise ToolError("Not permitted to use that account") from exc
```

---

## A call without `scope` never reuses a cached token in `non_strict` mode

**Error:** In `non_strict` mode a `get_token_on_behalf_of` call that leaves out `scope` never reuses a cached token.

**Fix:** You can leave out `scope`, but then Auth0 returns a token with no `scope`. Pass `scope` when the call should be able to reuse a cached token.

---

## `ConfigurationError` at startup with `non_strict` scope matching

**Error:** `ConfigurationError` at startup

**Fix:** `non_strict` needs an `IndexedTokenStore`, which also tracks the scopes of each saved token. A plain store, or no store at all, raises `ConfigurationError` at startup. Use an `IndexedTokenStore`, or switch back to `strict`, which works with any `AbstractTokenStore`.

---

## FastMCP only

### Every request gets a `401` because `resource_url` ends in `/mcp`

**Error:** Every request gets a `401`. The server advertises a `/mcp/mcp` resource, so the audience becomes that value and no longer matches the API registered in Auth0.

**Fix:** Make sure `MCP_RESOURCE_URL` does not end in the MCP path. FastMCP appends the MCP path to `resource_url` and advertises the result, and that value is the audience, so the API identifier in Auth0 must equal it, for example `https://your-api.example.com/mcp` for `resource_url="https://your-api.example.com"`.

### Tools fail with `UnauthenticatedError`

**Error:** `UnauthenticatedError: No MCP client in the current request context.` or `UnauthenticatedError: No principal in the current request context.`

**Fix:** Register the middleware as well as the provider, with `mcp.add_middleware(auth0.middleware)` after creating `FastMCP(auth=auth0.provider)`. The middleware puts the caller into the request context for tools, resources and prompts.

### Every request fails with `UnauthenticatedError: No verified access token on this request`

**Error:** `UnauthenticatedError: No verified access token on this request`, raised by the middleware before any tool, resource or prompt runs.

**Fix:** The middleware found no verified token on the request. Only `initialize`, `ping` and `server/discover` run without one. This usually means `FastMCP` was created without `auth=auth0.provider`, so no token was checked. Pass the provider.

### Requests get a `403` because of `required_scopes`

**Error:** A `403` with `insufficient_scope` and `Required scope: <scope>`, before any tool, resource or prompt runs.

**Fix:** `required_scopes` lists the scopes every request must carry, and FastMCP turns away any request whose token lacks one of them. Make sure the token carries every scope in that list. They are advertised automatically, so the client asks for them at login. Or leave `required_scopes` unset and gate each tool with `with_required_scopes`.
