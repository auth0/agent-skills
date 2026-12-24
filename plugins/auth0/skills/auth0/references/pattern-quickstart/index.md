# Quickstart

Start every new integration from the framework's quickstart in the Auth0 docs.
It is the only documentation source for the integration itself. Features added
afterwards (MFA, Organizations and so on) read the SDK's skill instead; see
the router.

## Read it

1. Find the entry. These have no libraries entry, so skip the grep and read
   their quickstart directly: `ionic-angular`, `ionic-react`, `ionic-vue` and
   `flutter-windows` (`/docs/quickstart/native/<name>.mdx`), and `wpf` and
   `winforms` (`/docs/quickstart/native/wpf-winforms.mdx`). Otherwise run one `grep` on the libraries page, using the Auth0
   docs reference: `grep -A14 '"name": "<Name>"' /docs/libraries.mdx`. Match the
   framework and the app type; an app and its API are separate entries (Express,
   Node (Express) API). Take the first entry with a Quickstart link. Docs names
   that differ from ours: `swift` is `iOS / macOS`, `kmp` is
   `Kotlin Multiplatform`, `spa-js` is `JavaScript`, `flask` and `server-python`
   are `Python`, and `-api` or `-jwt` is the "... API" entry. For `server-python`
   (no Flask), take only the `auth0-server-python` calls from the `Python`
   quickstart and wire them into the app's own framework; don't create a Flask
   app. FastAPI has no entry: read `/docs/quickstart/webapp/fastapi.mdx` for a web
   app and `/docs/quickstart/backend/fastapi.mdx` for an API. If the grep finds
   nothing, run `grep '"name"' /docs/libraries.mdx` once and take the closest
   name.
2. Read that quickstart page once, as the docs reference describes.
3. Write the code from it. Copy API names, imports and options exactly as the
   quickstart shows them: every type, method and property. If a name you
   remember differs from the quickstart's, use the quickstart's. Don't read
   `node_modules` or SDK source to learn the API.

For the integration, those two reads are all the docs you read, plus any line
ranges needed to get past the output cap in the docs reference. Don't use docs
search, list the docs tree, or open GitHub or other sites. Retry a read only if it fails or finds
nothing. If a step is missing, say so in your reply, make the simplest choice,
and carry on.

The Node SDKs and the `ai-mcp-*` and `ai-fastmcp-*` frameworks have no quickstart; read the bundled `references/framework-<name>/index.md` for them.

Quickstarts show `clientId` and `domain` inline. Don't copy them into source
files. Put them in `.env`, `app.json`, `strings.xml` or `Auth0.plist`, and read
them from there.

Work through the quickstart as a checklist and keep going until every step is
done: the dependency, the config for each platform (iOS and Android on mobile),
login, logout and credential storage. Stop to ask only when you are blocked.

## Gotchas

Where a quickstart is wrong, deprecated or silent, do this instead:

- Android: use `Auth0.getInstance(context)`, which reads `com_auth0_client_id` and
  `com_auth0_domain` from `strings.xml`. The quickstart's two-argument call is
  deprecated. Also add the `com.auth0.android:auth0` dependency, set `auth0Domain`
  and `auth0Scheme` in `manifestPlaceholders` in `build.gradle`, and store tokens
  with `SecureCredentialsManager`. Fall back to `CredentialsManager` only when
  `isDeviceIncompatible` is true.
- Swift (Auth0.swift v3): log out with `logout()` (`clearSession()` is v2), and
  use `UserProfile` and `credentialsManager.userProfile()` (`UserInfo` is v2).
  `Auth0.webAuth()` reads `Auth0.plist` from the main bundle; for a plist in a
  Swift package target, pass `bundle: .module`.
- React Native: configure both platforms: `CFBundleURLTypes` in the iOS
  `Info.plist`, and `auth0Domain` and `auth0Scheme` in `manifestPlaceholders` in
  `android/app/build.gradle`.
- Expo: set `customScheme` in the `react-native-auth0` plugin config in `app.json`,
  and pass the same `customScheme` to `authorize()` and `clearSession()`.
- Nuxt: for an API call, get the token on the server with
  `useAuth0(event).getAccessToken()`; the quickstart doesn't show it.
- Fastify API: register `@auth0/auth0-fastify-api` and protect routes with
  `preHandler: fastify.requireAuth()`; check a scope with
  `requireAuth({ scopes: 'read:messages' })`. Claims are on `request.user`. Don't
  verify JWTs by hand.
- Flask (`auth0-server-python`): the quickstart's in-memory stores are for
  development; use persistent stores in production.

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
  TEST_TOKEN=$(auth0 test token <client-id> --audience <api-identifier> --json 2>/dev/null | grep -o '"access_token": *"[^"]*"' | cut -d'"' -f4) && [ -n "$TEST_TOKEN" ] && printf 'Authorization: Bearer %s\n' "$TEST_TOKEN" | curl -H @- <url>
  ```

- Keep tokens in secure platform storage (Keychain, Keystore), not
  localStorage or UserDefaults, unless the SDK handles it. Request
  `offline_access` for refresh tokens.
- Ask whether to set up the tenant with the Auth0 CLI or by hand, and wait.
  Use credentials the user already gave. `auth0 login` waits on a person: ask
  the user to run it, or use the headless login in the tooling reference.
- Confirm the active tenant before creating anything. If it's wrong, the user
  runs `auth0 tenants use <domain>`.
- Get the latest SDK version from the package registry or the SDK's GitHub
  releases before giving install steps. That lookup is allowed outside
  the quickstart. Don't use a version from memory.
- Hook into the existing login and logout handlers. Add new UI only if there is
  none.
- Build to verify. If one build or typecheck runs over 2 minutes, stop waiting
  and say so. After 5 or 6 failed fixes, stop and ask. On mobile and desktop,
  remind the user to test on a device.
