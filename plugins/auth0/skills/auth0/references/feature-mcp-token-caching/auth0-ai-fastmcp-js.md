# Token Caching with @auth0/ai-fastmcp (Node.js)

Framework-specific surface only. The cache key, the scope-matching modes and the scope re-check are in the hub. The store, the keys, the revocation window and `non_strict` are those of `@auth0/ai-mcp`; this adapter adds no cache of its own, so the hub sends you to the `@auth0/ai-mcp` (Node.js) caching leaf for them.

---

## Turn caching on

Caching is opt-in. With no `tokenStore`, every `getTokenOnBehalfOf`, `getClientCredentialsToken` and `getTokenForConnection` call is a fresh request to Auth0 and nothing is kept. Pass a store to `createFastMcpAuth`, which reads the `AUTH0_*` variables from the environment:

```ts
import { MemoryIndexedTokenStore } from "@auth0/ai-mcp";
import { createFastMcpAuth } from "@auth0/ai-fastmcp";

export const auth = createFastMcpAuth({ tokenStore: new MemoryIndexedTokenStore() });
```

Or give the store to a client built with `createMcpClient` and pass it as `client` (it cannot be combined with inline client options). Tools do not change. A second `session.mcpClient.getTokenOnBehalfOf(...)` for the same audience and scopes by the same caller returns the stored token with no request to the tenant.

`scopeMatching: "non_strict"` needs an indexed store such as `MemoryIndexedTokenStore`, otherwise `createFastMcpAuth` throws `InvalidConfigurationError` and the server never starts.

---

## Several instances

`MemoryIndexedTokenStore` lives in one process: it is not shared between instances and is empty after a restart. That only costs extra exchanges. For instances that must share tokens, implement `TokenStore` (and `IndexedTokenStore` for `"non_strict"`) on shared storage and wrap it with `createEncryptedTokenStore`:

```ts
import { MemoryIndexedTokenStore, createEncryptedTokenStore } from "@auth0/ai-mcp";
import { createFastMcpAuth } from "@auth0/ai-fastmcp";

const secret = process.env.TOKEN_STORE_SECRET;
if (secret === undefined) throw new Error("TOKEN_STORE_SECRET is not set.");

export const auth = createFastMcpAuth({
  // Replace MemoryIndexedTokenStore with your shared store.
  tokenStore: createEncryptedTokenStore(new MemoryIndexedTokenStore(), { secret }),
  scopeMatching: "non_strict",
});
```

The wrapper encrypts every value before it reaches the inner store. The secret must be at least 32 characters (use 32 random bytes from a secret manager), every instance sharing the storage needs the same one, and there is no rotation: a changed secret makes old entries misses. A stored token is a credential for your downstream API until it expires, so treat the store like any place that holds credentials.

The cache and the session binding of stateful servers are separate: the binding only remembers which subject owns a `mcp-session-id` and never holds a token.
