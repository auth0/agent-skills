# Quickstart

How to start an integration: the rules that apply to every one, then how to find
and read the framework's quickstart.

## Rules

- Never read `.env` or other secret files (`appsettings*.json`, user-secrets)
  unless the user gives explicit permission. Before writing to an env or config
  file, ask for confirmation and wait. Never commit secrets; add `.env` to
  `.gitignore`.
- A client secret stays on the server. Browser, mobile and desktop apps use
  PKCE and have none. Don't run `auth0 apps show --reveal-secrets` yourself; ask
  the user to run it in their own terminal. Most flows don't need the secret.
- Never echo credentials or tokens in a response or in terminal output. Send
  Auth0 CLI output to a temp file, read the values from it, write them to the
  config file, then delete the temp file. Mask the domain when you confirm the
  tenant (`your-te****.us.auth0.com`).
- Never see, print, log or store an access token. To test an API, ask first,
  then capture the token in a shell variable and use it in the same command:

  ```bash
  TEST_TOKEN=$(auth0 test token <client-id> --audience <api-identifier>) && [ -n "$TEST_TOKEN" ] && echo "Token acquired (${#TEST_TOKEN} chars)" && curl -H "Authorization: Bearer $TEST_TOKEN" <url>
  ```

  Don't run `auth0 test token` or call `/oauth/token` on its own, and don't ask
  the user to paste a token.
- Keep tokens in platform secure storage (Keychain, Keystore, SecureStorage),
  never in localStorage or UserDefaults, unless the SDK handles it. Request
  `offline_access` when the app needs refresh tokens.
- Ask whether to set up the tenant with the Auth0 CLI or manually, and wait.
  Don't default to manual. If the user already gave the credentials, use them.
- Plain `auth0 login` waits on a human. Ask the user to run it, or use the
  headless login in the tooling reference. Check the CLI with `auth0 --version`
  and `auth0 tenants list --csv --no-input`; if that fails, help with install
  and login, or use manual setup.
- Confirm the active tenant before creating anything. If it's wrong, the user
  runs `auth0 tenants use <domain>`.
- Fetch the latest SDK version before giving install steps
  (`gh api repos/<org>/<repo>/releases/latest --jq '.tag_name'` or
  `npm view <package> version`); a monorepo SDK tags each package, so filter by
  its prefix. Don't use a version from memory.
- Hook into existing login and logout handlers. Add new UI only if there are
  none.
- Build to verify. After 5 to 6 failed fixes, stop and ask. On mobile and
  desktop, remind the user to test on a physical device.

## Find the quickstart

Read the Auth0 docs libraries page (`/docs/libraries.mdx`) with the Auth0 docs
reference. It lists every SDK with its GitHub repo and quickstart, grouped by
app type: SPA, Regular Web Application, Backend and API, Native. An app and its
API are separate entries (Express, Node (Express) API), so match the framework
and the app type.

- Pick the entry that has a Quickstart link. A name can match twice (`Java`);
  take the first hit.
- An `-api` or `-jwt` slug is the "... API" entry (Express API is
  `Node (Express) API`). The vanilla JS SDK is `JavaScript`, not `JS SDK`.
- Read the entry's Quickstart page, and use that quickstart's SDK package.
- The Node SDKs have no quickstart; Step 4 loads their own reference.
