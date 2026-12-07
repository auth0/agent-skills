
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

**For automated setup with Auth0 CLI**, see the Setup Guide section below for complete scripts.

**For manual setup:**

Create `.env` file:

```bash
VITE_AUTH0_DOMAIN=your-tenant.auth0.com
VITE_AUTH0_CLIENT_ID=your-client-id
```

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
- Protected routes with navigation guards → see "Beyond the basics" below
- API calls with tokens → see "Beyond the basics" below
- Error handling → see "Beyond the basics" below

## References

Run `auth0 docs search "vue"` for the latest Auth0 docs on this topic.

- [Auth0 Vue SDK Documentation](https://auth0.github.io/auth0-vue/)
- [Auth0 Vue Quickstart](https://auth0.com/docs/quickstart/spa/vuejs)
- [SDK GitHub Repository](https://github.com/auth0/auth0-vue)

---

## Beyond the basics: read the SDK's own docs

Protected routes and the navigation guard, where users land after login, API
calls with access tokens, token errors and caching, using the SDK outside a
component, organizations, MFA, passkeys and DPoP are documented and versioned in
the SDK repository, not here.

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
   (the `docs/integration-guide` branch, not `main`). It is the entry point: it
   lists the mistakes that cost the most time, a troubleshooting table, and
   which document to open for which task.
3. Open the documents it lists on the same branch; its relative links resolve
   from the repository root, for example
   `https://github.com/auth0/auth0-vue/blob/docs/integration-guide/guides/protecting-routes.md`.
   Follow its index instead of guessing file names.

Do this before writing route-guard, token or API-call code, rather than
reconstructing it from memory.

---

# Auth0 Vue Setup Guide

Complete setup instructions with automated scripts and manual configuration options.

---

## Quick Setup (Automated)

**Never read the contents of `.env` at any point during setup.** The file may contain sensitive secrets that should not be exposed in the LLM context. If you determine you need to read the file for any reason, ask the user for explicit permission before doing so — do not proceed until the user confirms.

**Before running any part of this setup that writes to `.env`, you must ask the user for explicit confirmation.** Follow the steps below precisely.

### Step 1: Check for existing .env and confirm with user

Before writing to `.env`, check whether the file already exists:

```bash
test -f .env.local && echo "ENV_LOCAL_EXISTS" || echo "ENV_LOCAL_NOT_FOUND"
test -f .env && echo "ENV_EXISTS" || echo "ENV_NOT_FOUND"
```

Then ask the user for explicit confirmation before proceeding — do not continue until the user confirms:

- If neither `.env` nor `.env.local` exists, ask:
  - Question: "This setup will create a `.env` file containing Auth0 credentials (domain and client ID). Do you want to proceed?"
  - Options: "Yes, create .env" / "No, I'll configure it manually"

- If `.env.local` or `.env` **already exists**, ask:
  - Question: "An env file already exists and may contain secrets unrelated to Auth0. This setup will append Auth0 credentials to `.env.local` (if present, since it overrides `.env`) or `.env`, without modifying existing content. Do you want to proceed?"
  - Options: "Yes, append to the existing env file" / "No, I'll update it manually"

**Do not proceed with writing to `.env` unless the user selects the confirmation option.**

### Step 2: Run automated setup (only after confirmation)

#### Bash Script (macOS/Linux)

Run this script to automatically set up everything:

```bash
#!/bin/bash

# Detect OS and install Auth0 CLI if needed
if ! command -v auth0 &> /dev/null; then
  echo "Installing Auth0 CLI..."
  if [[ "$OSTYPE" == "darwin"* ]]; then
    brew install auth0
  elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Download and review the install script before executing
    curl -sSfL https://raw.githubusercontent.com/auth0/auth0-cli/main/install.sh -o /tmp/auth0-install.sh
    echo "⚠️  Review the install script at /tmp/auth0-install.sh before running"
    sh /tmp/auth0-install.sh -b /usr/local/bin
    rm /tmp/auth0-install.sh
  fi
fi

# Check if logged in to Auth0
if ! auth0 tenants list &> /dev/null; then
  echo "======================================"
  echo "Auth0 Login Required"
  echo "======================================"
  read -p "Do you have an Auth0 account? (y/n): " HAS_ACCOUNT

  if [[ "$HAS_ACCOUNT" != "y" ]]; then
    echo "Let's create your free Auth0 account!"
    echo "1. Visit: https://auth0.com/signup"
    echo "2. Sign up with your email or GitHub"
    echo "3. Choose a tenant domain"
    read -p "Press Enter when you've created your account..."
  fi

  auth0 login
fi

# qs setup replaces an existing .env (and Vite lets .env.local override it), so use it
# only for a Vite project with neither file yet.
if [ ! -f .env ] && [ ! -f .env.local ] && { [ -f vite.config.ts ] || [ -f vite.config.js ] || [ -f vite.config.mjs ]; }; then
  if ! auth0 qs setup --app --framework vue --build-tool vite --type spa --port 5173; then
    echo "❌ auth0 qs setup failed"
    exit 1
  fi
else
  # List apps and prompt for selection
  echo "Your Auth0 applications:"
  auth0 apps list

  read -p "Enter your Auth0 app ID (or press Enter to create new): " APP_ID

  if [ -z "$APP_ID" ]; then
    echo "Creating new Auth0 SPA application..."
    APP_NAME="${PWD##*/}-vue-app"
    APP_ID=$(auth0 apps create \
      --name "$APP_NAME" \
      --type spa \
      --auth-method None \
      --callbacks "http://localhost:5173,http://localhost:3000" \
      --logout-urls "http://localhost:5173,http://localhost:3000" \
      --origins "http://localhost:5173,http://localhost:3000" \
      --web-origins "http://localhost:5173,http://localhost:3000" \
      --metadata "created_by=agent_skills" \
      --json-compact | jq -r '.client_id')
    echo "Created app with ID: $APP_ID"
  fi

  # Get app details and append Auth0 credentials to .env
  echo "Fetching Auth0 credentials..."
  AUTH0_DOMAIN=$(auth0 apps show "$APP_ID" --json-compact | jq -r '.domain')
  AUTH0_CLIENT_ID=$(auth0 apps show "$APP_ID" --json-compact | jq -r '.client_id')

  # Append to .env.local if it exists (it overrides .env), otherwise to .env
  TARGET_FILE=$([ -f .env.local ] && echo .env.local || echo .env)
  cat >> "$TARGET_FILE" << EOF
VITE_AUTH0_DOMAIN=$AUTH0_DOMAIN
VITE_AUTH0_CLIENT_ID=$AUTH0_CLIENT_ID
EOF
  echo "Appended to $TARGET_FILE:"
  echo "  VITE_AUTH0_DOMAIN=$AUTH0_DOMAIN"
  echo "  VITE_AUTH0_CLIENT_ID=$AUTH0_CLIENT_ID"
fi

echo "✅ Auth0 configuration complete!"
```

#### PowerShell Script (Windows)

```powershell
# Install Auth0 CLI if not present
if (!(Get-Command auth0 -ErrorAction SilentlyContinue)) {
  Write-Host "Installing Auth0 CLI..."
  scoop install auth0
}

# Check if logged in
try {
  auth0 tenants list | Out-Null
} catch {
  Write-Host "======================================"
  Write-Host "Auth0 Login Required"
  Write-Host "======================================"

  $hasAccount = Read-Host "Do you have an Auth0 account? (y/n)"

  if ($hasAccount -ne "y") {
    Write-Host "Let's create your free Auth0 account!"
    Write-Host "1. Visit: https://auth0.com/signup"
    Write-Host "2. Sign up with your email or GitHub"
    Read-Host "Press Enter when you've created your account"
  }

  auth0 login
}

# List and select app
Write-Host "Your Auth0 applications:"
auth0 apps list

$appId = Read-Host "Enter your Auth0 app ID (or press Enter to create new)"

if ([string]::IsNullOrEmpty($appId)) {
  $appName = Split-Path -Leaf (Get-Location)
  Write-Host "Creating new Auth0 SPA application..."
  $appJson = auth0 apps create --name "$appName-vue-app" --type spa `
    --auth-method None `
    --callbacks "http://localhost:5173,http://localhost:3000" `
    --logout-urls "http://localhost:5173,http://localhost:3000" `
    --origins "http://localhost:5173,http://localhost:3000" `
    --web-origins "http://localhost:5173,http://localhost:3000" `
    --metadata "created_by=agent_skills" --json

  $appId = ($appJson | ConvertFrom-Json).client_id
  Write-Host "Created app with ID: $appId"
}

# Get credentials and create .env
Write-Host "Fetching Auth0 credentials..."
$appDetails = auth0 apps show $appId --json | ConvertFrom-Json

@"
VITE_AUTH0_DOMAIN=$($appDetails.domain)
VITE_AUTH0_CLIENT_ID=$($appDetails.client_id)
"@ | Out-File -FilePath .env -Encoding UTF8 -Append

Write-Host "✅ Auth0 configuration complete!"
Write-Host "Appended to .env:"
Write-Host "  VITE_AUTH0_DOMAIN=$($appDetails.domain)"
Write-Host "  VITE_AUTH0_CLIENT_ID=$($appDetails.client_id)"
```

---

## Manual Setup

### Step 1: Install SDK

```bash
npm install @auth0/auth0-vue
```

### Step 2: Install Auth0 CLI

**macOS:**
```bash
brew install auth0
```

**Linux (review script before executing):**
```bash
curl -sSfL https://raw.githubusercontent.com/auth0/auth0-cli/main/install.sh -o /tmp/auth0-install.sh
# Review the script before running: cat /tmp/auth0-install.sh
sh /tmp/auth0-install.sh
rm /tmp/auth0-install.sh
```

**Windows:**
```powershell
scoop install auth0
```

### Step 3: Get Credentials

```bash
# Login to Auth0
auth0 login

# List your apps
auth0 apps list

# Get app details
auth0 apps show <app-id>
```

### Step 4: Create .env File

```bash
VITE_AUTH0_DOMAIN=<your-tenant>.auth0.com
VITE_AUTH0_CLIENT_ID=<your-client-id>
```

---

## Creating Auth0 Application via Dashboard

1. Go to [Auth0 Dashboard](https://manage.auth0.com)
2. Navigate to **Applications** → **Applications**
3. Click **Create Application**
4. Choose **Single Page Web Applications**
5. Configure:
   - **Allowed Callback URLs**: `http://localhost:5173, http://localhost:3000`
   - **Allowed Logout URLs**: `http://localhost:5173, http://localhost:3000`
   - **Allowed Web Origins**: `http://localhost:5173, http://localhost:3000`
   - **Allowed Origins (CORS)**: `http://localhost:5173, http://localhost:3000`
6. Copy your **Domain** and **Client ID**
7. Create `.env` file as shown above

---

## Troubleshooting

### Environment Variables Not Loading

**Issue**: Variables not available in app

**Solution:**
- Ensure variables start with `VITE_` prefix
- Restart dev server after creating `.env`
- Check file is named exactly `.env` (not `.env.local`)
- Vite only loads variables at build time, not runtime

### Auth0 CLI Issues

**Browser doesn't open:**
```bash
auth0 login --no-input   # prints the URL and code instead of opening a browser
```

**"Not logged in" error:**
```bash
auth0 logout
auth0 login
```

### CORS Errors

**Issue**: CORS errors when logging in

**Solution:**
- Add your app URL to "Allowed Web Origins" in Auth0 Dashboard
- Ensure callback URLs include protocol (`http://` or `https://`)
- For local dev, use `http://localhost:5173` (Vite default)

---

## Next Steps

After setup is complete:
1. Return to the main skill guide for integration steps
