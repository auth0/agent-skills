
# Auth0 Vue.js Integration

Add authentication to Vue.js 3 single-page applications using @auth0/auth0-vue.

## Critical rules

- Before running any setup step that writes to `.env`, you MUST ask the user for explicit confirmation and wait for their answer.
- Never read the contents of `.env`; if you must, ask the user for explicit permission first.

## Prerequisites

- Vue 3+ application (Vite or Vue CLI)
- Auth0 account and application configured
- If Auth0 isn't set up yet, set it up first with the Auth0 CLI (`auth0 login`, then `auth0 apps create`)

## When NOT to Use

- **Server-side rendered Vue apps** - See [Auth0 Nuxt.js guide](https://auth0.com/docs/quickstart/webapp/nuxt) for SSR patterns
- **Vue 2 applications** - This SDK supports Vue 3 only; the SDK repo has a [Vue 2 tutorial](https://github.com/auth0/auth0-vue/blob/main/tutorial/vue2-login.md)
- **Embedded login** - This SDK uses Auth0 Universal Login (redirect-based)
- **Backend API authentication** - Use express-openid-connect or JWT validation instead

## Quick Start Workflow

### 1. Install SDK

```bash
npm install @auth0/auth0-vue
```

### 2. Configure Environment

Create the Auth0 application and put its domain and client ID in the env file with the Auth0 CLI (`tooling-cli` has the full command reference). The Critical rules above apply: ask before writing, never read `.env`.

- **Vite project with neither `.env` nor `.env.local`:** `auth0 qs setup --app --framework vue --build-tool vite --type spa --port 5173`. It replaces an existing `.env`, and Vite lets `.env.local` override `.env`, so do not use it when either file exists. Step 3 reads `VITE_AUTH0_DOMAIN` and `VITE_AUTH0_CLIENT_ID`; if the user says the variables have other names, change the code, do not open the file.
- **Anything else:** create the app yourself, then append the two values (to `.env.local` if it exists, otherwise `.env`) after the user confirms:

  ```bash
  auth0 apps create --name "<name>" --type spa --auth-method None \
    --callbacks "http://localhost:5173" --logout-urls "http://localhost:5173" \
    --web-origins "http://localhost:5173" --origins "http://localhost:5173"
  auth0 apps show <client-id>        # domain and client ID
  ```

  `--web-origins` is not optional for a SPA: without it silent authentication fails. `--origins` alone succeeds and leaves it empty.

The env file ends up with:

```bash
# .env
VITE_AUTH0_DOMAIN=your-tenant.auth0.com
VITE_AUTH0_CLIENT_ID=your-client-id
```

Variables not picked up: they must start with `VITE_`, and the dev server must be restarted after the file changes.

### 3. Configure Auth0 Plugin

Update `src/main.ts`:

```typescript
import { createApp } from 'vue';
import { createAuth0 } from '@auth0/auth0-vue';
import App from './App.vue';

const app = createApp(App);

app.use(
  createAuth0({
    domain: import.meta.env.VITE_AUTH0_DOMAIN,
    clientId: import.meta.env.VITE_AUTH0_CLIENT_ID,
    authorizationParams: {
      redirect_uri: window.location.origin
    }
  })
);

app.mount('#app');
```

### 4. Add Authentication UI

Create a login component:

```vue
<script setup lang="ts">
import { useAuth0 } from '@auth0/auth0-vue';

const { loginWithRedirect, logout, isAuthenticated, user, isLoading } = useAuth0();

const logoutAndReturn = () => logout({ logoutParams: { returnTo: window.location.origin } });
</script>

<template>
  <div>
    <div v-if="isLoading">Loading...</div>

    <div v-else-if="isAuthenticated">
      <img :src="user?.picture" :alt="user?.name" />
      <span>Welcome, {{ user?.name }}</span>
      <button @click="logoutAndReturn">Logout</button>
    </div>

    <button v-else @click="loginWithRedirect()">
      Login
    </button>
  </div>
</template>
```

### 5. Test Authentication

Start your dev server and test the login flow:

```bash
npm run dev
```

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Auth0 application is not a Single Page Application | Create a **Single Page Application** (no client secret) |
| Forgot to add URLs in Auth0 Dashboard | Add your application URL (e.g., `http://localhost:5173`, `https://app.example.com`) to **Allowed Callback URLs**, **Allowed Logout URLs** and **Allowed Web Origins** |
| `redirect_uri` points at a protected route | It must be a public route, or the app loops between itself and Auth0 |
| `app.use(createAuth0(...))` before `app.use(router)` | Register the router first, or the user is not sent back to the page they asked for |
| Calling `handleRedirectCallback()` yourself | The plugin already handles the callback when it is installed; do not add your own |
| Using wrong env var prefix | Vite requires `VITE_` prefix, Vue CLI uses `VUE_APP_` |
| Not handling loading state | Always check `isLoading` before rendering auth-dependent UI |
| Storing tokens in localStorage | Never manually store tokens - SDK handles secure storage automatically |
| Missing createAuth0 plugin registration | Must call `app.use(createAuth0({...}))` before mounting app |
| Accessing auth before plugin loads | Wrap auth-dependent code in `v-if="!isLoading"` |
| Persisting tokens with `cacheLocation: 'localstorage'` to survive refreshes | Leave the default (`memory`); the SDK restores the session silently. See the SDK docs below before changing it |

## Related Capabilities

- Initial Auth0 setup → set it up with the Auth0 CLI (`auth0 login`, then `auth0 apps create`)
- Migrating from another auth provider → ask for migration (migrate)
- Multi-factor authentication → ask for MFA (feature:mfa)
- Managing Auth0 resources from the terminal → the Auth0 CLI (`tooling-cli`)

## Quick Reference

**Core Composables:**
- `useAuth0()` - Main authentication composable
- `isAuthenticated` - Reactive check if user is logged in
- `user` - Reactive user profile information
- `loginWithRedirect()` - Initiate login
- `logout()` - Log out user
- `getAccessTokenSilently()` - Get access token for API calls

**DPoP composables** (require `useDpop: true` in `createAuth0` config):
- `createFetcher(config)` — returns a DPoP-aware `fetch`-compatible function
- `generateDpopProof(params)` — manually generate a DPoP proof JWT
- `getDpopNonce(id?)` / `setDpopNonce(nonce, id?)` — read/store the server DPoP nonce
For full DPoP setup, ask for DPoP token binding (feature:dpop).

**Common Use Cases:**
- Login/Logout buttons → See Step 4 above
- Protected routes with navigation guards → see "Beyond the basics" below (always read it)
- API calls with tokens → see "Beyond the basics" below (always read it)
- Error handling → see "Beyond the basics" below (always read it)

## References

Run `auth0 docs search "vue"` for the latest Auth0 docs on this topic.

- [Auth0 Vue SDK Documentation](https://auth0.github.io/auth0-vue/)
- [Auth0 Vue Quickstart](https://auth0.com/docs/quickstart/spa/vuejs)
- [SDK GitHub Repository](https://github.com/auth0/auth0-vue)

---

## Beyond the basics: always read the SDK's INTEGRATION.md

**Before you write or change any Auth0 code in a Vue app, read the SDK's
`INTEGRATION.md`, whatever the task is.** It is short. It lists the mistakes that
cost the most time and which SDK document covers which task. Check it for
anything that applies to the work at hand, and open the documents it points to.
Do not decide up front that your task is too small or too simple for it: this
file only covers setup, and the SDK documents everything else (protected routes
and the navigation guard, where users land after login, API calls with access
tokens, token errors and caching, using the SDK outside a component,
organizations, MFA, passkeys and DPoP).

> **TEMPORARY — until `INTEGRATION.md` is merged to `auth0-vue` `main` and
> released.** The SDK docs are not on `main` and no published version ships them
> yet, so they live on the `docs/integration-guide` branch. Do not look for them
> in `node_modules`. When this note is removed, read
> `node_modules/@auth0/auth0-vue/INTEGRATION.md` first and fall back to the
> `main` URL.

1. Check that `@auth0/auth0-vue` is installed (`package.json`). If it is not,
   install it first.
2. Read
   `https://github.com/auth0/auth0-vue/blob/docs/integration-guide/INTEGRATION.md`
   (the `docs/integration-guide` branch, not `main`).
3. Open the documents it lists for your task. Its links are relative to the
   file that contains them, on the same branch, for example
   `https://github.com/auth0/auth0-vue/blob/docs/integration-guide/guides/protecting-routes.md`.
   Follow its index instead of guessing file names.
