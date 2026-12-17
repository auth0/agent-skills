# Quickstart

Start every integration from the framework's quickstart in the Auth0 docs.

## Find and read it

Make exactly two docs reads, in this order, using the Auth0 docs reference:

1. Look up the framework in the libraries page. Run one `grep` for its entry:
   `grep -A14 '"name": "<Name>"' /docs/libraries.mdx`. Match the framework and
   the app type (an app and its API are separate entries, such as Express and
   Node (Express) API). Take the first entry with a Quickstart link. Slugs
   that differ from the docs name: `-api` and `-jwt` are the "... API" entry,
   and `spa-js` is `JavaScript`.
2. Read that quickstart page once. It is your only source for the package,
   setup steps and code.

Then write the code. Don't search the docs, list the docs tree, read other docs
pages, or open GitHub or any other site. If the quickstart is missing a step,
use the SDK reference in this skill if there is one. Otherwise tell the
developer what is missing and ask. Retry a read only if it fails.

The Node SDKs have no quickstart; Step 4 loads their own reference.

Quickstarts show `clientId` and `domain` inline. Don't copy them into source
files. Put them in `.env`, `app.json`, `strings.xml` or `Auth0.plist`, and read
them from there. On mobile, configure both iOS and Android.

Before you finish, go through the quickstart step by step and check each one is
in your code: the dependency, the platform config, login, logout and credential
storage.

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
- Build to verify. If one build or typecheck runs over 2 minutes, stop waiting
  and say so. After 5 or 6 failed fixes, stop and ask. On mobile and desktop,
  remind the user to test on a device.
