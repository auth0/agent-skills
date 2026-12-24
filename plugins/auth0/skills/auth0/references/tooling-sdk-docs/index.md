# Auth0 SDK skills

How to read an Auth0 SDK's own skill for a feature. Read it before writing
code against the SDK for that feature. It is written by the SDK's team for the
SDK's API, so it wins over the Auth0 docs on code. The docs supply what it
leaves out: the dashboard and tenant steps.

## Find the SDK's skills

Each SDK keeps one folder per feature, `<skills>/<feature>/SKILL.md`, on its
`feature/skill` branch. Find the project's SDK in the table.

| Installed package | Repo | `<skills>` folder | Features |
|---|---|---|---|
| `react-native-auth0` | `react-native-auth0` | `skills` | `mfa`, `organizations`, `passkeys`, `custom-token-exchange` |
| `@auth0/auth0-react` | `auth0-react` | `skills` | `mfa`, `organizations`, `passkeys`, `custom-token-exchange`, `enterprise-connect`, `token-vault` |
| `@auth0/auth0-vue` | `auth0-vue` | `skills` | `mfa`, `organizations`, `passkeys`, `enterprise-connect` |
| `@auth0/auth0-angular` | `auth0-angular` | `projects/auth0-angular/skills` | `mfa`, `organizations`, `passkeys`, `enterprise-connect` |
| `@auth0/auth0-spa-js` | `auth0-spa-js` | `skills` | `mfa`, `organizations`, `passkeys`, `custom-token-exchange`, `enterprise-connect`, `token-vault` |
| `@auth0/nextjs-auth0` | `nextjs-auth0` | `skills` (start at `skills/SKILL.md`) | `mfa`, `organizations`, `passkeys`, `custom-token-exchange`, `enterprise-connect`, `token-vault` |
| `@auth0/auth0-server-js` | `auth0-auth-js` | `packages/auth0-server-js/skills` | `mfa`, `organizations`, `passkeys`, `custom-token-exchange`, `enterprise-connect`, `token-vault` |
| `express-openid-connect` | `express-openid-connect` | `skills` | `mfa`, `organizations` |
| `Auth0.swift` (Swift package `Auth0`) | `Auth0.swift` | `skills` | `mfa`, `organizations`, `passkeys`, `custom-token-exchange` |
| `com.auth0.android:auth0` | `Auth0.Android` | `skills` | `mfa`, `organizations`, `passkeys`, `custom-token-exchange` |

The table is a snapshot. Before relying on a missing feature, list the folder
(the first command below).

## Read a skill

All repos are under `github.com/auth0`. Read from the `feature/skill` branch:

```bash
# which features the SDK has
curl -s "https://api.github.com/repos/auth0/<repo>/contents/<skills>?ref=feature/skill" | grep '"name"'

# one skill
curl -s "https://raw.githubusercontent.com/auth0/<repo>/feature/skill/<skills>/<feature>/SKILL.md"
```

`@auth0/nextjs-auth0` also ships the skills inside its package: if
`node_modules/@auth0/nextjs-auth0/skills/` exists, read that copy instead, as
it matches the installed version.

Each skill states its minimum SDK version and `metadata.library_version`, the
version it was written against. The branch can be ahead of the installed
version, so check the installed version against the minimum and say in your
report that you read the skill from the branch. Run the skill's Verify section
when it has one.

## If there is no skill

If the SDK isn't in the table, the branch or folder doesn't exist, or the SDK
has no skill for the feature, read the feature's page in the Auth0 docs
instead (see [`references/tooling-auth0-docs/index.md`](../tooling-auth0-docs/index.md))
and say that no SDK skill was available. Don't write the SDK's API from
memory; if the docs show no code for the SDK, check the installed package's
types and README.
