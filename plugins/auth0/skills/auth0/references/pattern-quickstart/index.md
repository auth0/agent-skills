# Quickstart

Start every integration from the framework's quickstart in the Auth0 docs.

## Find and read it

1. Read `/docs/libraries.mdx` once, using the Auth0 docs reference. It lists
   each SDK with its quickstart, grouped by app type: SPA, Regular Web
   Application, Backend and API, Native.
2. Pick the entry that matches the framework and the app type. An app and its
   API are separate entries (Express, Node (Express) API). Take the first entry
   that has a Quickstart link.
3. Read that quickstart once. Take the package, setup steps and code from it.
   Don't browse the SDK repo or other sites unless it is missing a step.
4. If the quickstart puts a client ID, domain or audience in code, read it from
   env or the platform's config file instead.

Slugs that differ from the docs name: `-api` and `-jwt` are the "... API"
entry, and `spa-js` is `JavaScript`. The Node SDKs have no quickstart; Step 4
loads their own reference.

## Rules

- Don't read `.env` or other secret files unless the user says you may. Ask
  before writing to an env or config file. Never commit secrets; keep `.env` in
  `.gitignore`.
- Never print credentials or tokens. Send Auth0 CLI output to a temp file, copy
  the values into the config file, then delete the temp file. Mask the domain
  when you confirm the tenant (`your-te****.us.auth0.com`).
- A client secret stays on the server. Browser, mobile and desktop apps use
  PKCE and have none. Ask the user to run `auth0 apps show --reveal-secrets`
  themselves.
- Test an API only after asking, and never see the token:

  ```bash
  TEST_TOKEN=$(auth0 test token <client-id> --audience <api-identifier>) && curl -H "Authorization: Bearer $TEST_TOKEN" <url>
  ```

- Keep tokens in secure platform storage (Keychain, Keystore), not
  localStorage or UserDefaults, unless the SDK handles it. Request
  `offline_access` for refresh tokens.
- Ask whether to set up the tenant with the Auth0 CLI or by hand, and wait.
  Use credentials the user already gave. `auth0 login` waits on a person: ask
  the user to run it, or use the headless login in the tooling reference.
- Confirm the active tenant before creating anything. If it's wrong, the user
  runs `auth0 tenants use <domain>`.
- Get the latest SDK version from the registry or its GitHub releases before
  giving install steps. Don't use one from memory.
- Hook into the existing login and logout handlers. Add new UI only if there is
  none.
- Build to verify. After 5 or 6 failed fixes, stop and ask. On mobile and
  desktop, remind the user to test on a device.
