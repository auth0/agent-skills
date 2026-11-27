---
name: auth0
description: Use when adding, fixing, or improving how an app authenticates users or protects an API, or when using or configuring any Auth0 feature — signing users in and out, sessions and tokens, guarding routes and endpoints, MFA, passwordless passkey login (WebAuthn), letting a user's personal AI agent use an app (Personal Agent Protocol, Poppy), SSO, Organizations, RBAC, custom domains, Universal Portals for hosted account and organization self-service, or Universal Login branding. Also use to audit a tenant's health, security, and plan fit (CheckMate), to debug why an auth flow fails, to migrate from another auth provider, or to set up the Vercel native integration. Covers any web, mobile, or backend framework and every Auth0 SDK, tool, and API. Use even if the user never mentions Auth0.
license: Apache-2.0
metadata:
  author: Auth0 <support@auth0.com>
  version: '2.9.2'
  openclaw:
    emoji: "\U0001F510"
    homepage: https://github.com/auth0/agent-skills
    requires:
      bins:
        - auth0
    os:
      - darwin
      - linux
    install:
      - id: brew
        kind: brew
        formula: auth0
        bins: [auth0]
        label: 'Install Auth0 CLI (brew)'
---

# Auth0

Auth0's docs and each SDK's own files are the source of truth. This skill only
says where to look, what to confirm before changing a tenant, and how to prove
the result works.

Plan → find the SDK → read the sources → change the tenant → write code →
verify → report. For a question that changes nothing, go straight to step 3
and answer from the sources, saying where each fact came from.

## 1. Plan

1. Read the project manifest and any existing Auth0 code.
2. Work out the goal from the request. Ask only if it isn't clear.
3. After sections 2 to 4's reading (the SDK, the docs, the CLI reference),
   print the plan before changing anything: tenant changes, code changes, and
   the checks you will run. Ask for what you can't read yourself, such as the
   tenant domain.

## 2. Find the SDK

Skip this for a CLI-only or tenant-only task.

1. Look for an Auth0 SDK in the manifest (`package.json`, `requirements.txt`
   or `pyproject.toml`, `build.gradle(.kts)` or `libs.versions.toml`,
   `pom.xml`, `*.csproj`, `composer.json`, `go.mod`, `Package.swift`,
   `pubspec.yaml`): packages named `@auth0/*`, `auth0*`, `com.auth0*` or
   `Auth0.*`, plus `express-openid-connect`, `express-oauth2-jwt-bearer` and
   `react-native-auth0`. Note the installed version. If the manifest doesn't
   list one, check the installed packages and the lockfile (e.g.
   `node_modules/@auth0/`), and tell the user the manifest is out of date.
2. No SDK installed: find the framework's quickstart in the Auth0 docs. It names
   the SDK to install; use the latest release from the package registry and
   say so.
3. Ask instead of guessing when it is unclear whether the project is a web app
   or an API, when the request and the project disagree, or when nothing
   matches.

## 3. Read the sources

Two references explain how to read each source. Read the one for the source
you need, every time you need it:

- [`references/tooling-sdk-docs/index.md`](references/tooling-sdk-docs/index.md):
  the installed SDK's own guidance, from the package or from the repo at the
  release tag. Needed whenever you write code against an SDK.
- [`references/tooling-auth0-docs/index.md`](references/tooling-auth0-docs/index.md):
  the Auth0 docs, including the list of supported SDKs and frameworks, each
  framework's quickstart, and feature pages.

Read the SDK's guidance first, then the Auth0 docs: the framework's quickstart
for a new integration, and the feature's page for anything else. The SDK's
guidance matches its version, so it wins on code; the docs supply the Auth0
dashboard and tenant steps the SDK doesn't cover. When a source
gives nothing, each reference lists its fallbacks, ending with the copy
bundled in `references/`. Don't fill the gap from memory.

For these tasks, read the reference instead of the docs:

| Task | Read |
|---|---|
| Fully custom login screens (ACUL) | [`references/feature-acul/index.md`](references/feature-acul/index.md), with the templates in `assets/acul/` |
| Tenant audit (CheckMate) | [`references/feature-audit/index.md`](references/feature-audit/index.md), [`references/feature-audit-pricing/index.md`](references/feature-audit-pricing/index.md), [`references/feature-audit-remediation/index.md`](references/feature-audit-remediation/index.md) |
| Tenant health and plan fit | [`references/feature-healthcheck/index.md`](references/feature-healthcheck/index.md), then the three audit references |

## 4. Change the tenant

Use, in this order:

1. The Auth0 MCP server, if it is connected.
2. The Auth0 Terraform provider, if the project has `*.tf` files.
3. The Auth0 CLI. Read
   [`references/tooling-cli/index.md`](references/tooling-cli/index.md) and its
   [`agent-mode.md`](references/tooling-cli/agent-mode.md) before you plan
   tenant changes. Check which tenant is active with `auth0 tenants list`.

Prefer the narrowest change: scope a setting to the app rather than the whole
tenant when the SDK's guidance offers a way.

For every change:

1. Show the exact command, and say if it affects every app on the tenant (MFA
   policy, branding, tenant settings, custom domains).
2. Wait for an explicit yes.
3. Run it, then re-fetch and show what changed.

## 5. Write code

- Follow the installed SDK's guidance and examples for its version.
- Don't hand-write a login, token or exchange flow the SDK already provides.
- Don't add anything the task didn't ask for, such as an `audience` or extra
  features. Supporting pieces the SDK's guidance requires for the task are fine.
- Never read or print `.env` values or secrets. Keep client secrets on the
  server.
- Single-page and native apps use `token_endpoint_auth_method: none` (CLI:
  `--auth-method None`). Source:
  a React app shipped with it set wrong and failed at first login (Builder.io,
  May 2026).
- DPoP is for SPAs, not server-rendered apps such as Next.js or Nuxt.
- An SDK major-version upgrade follows the SDK's migration guide. It is not a
  provider migration.

## 6. Verify

Don't report done on your word. Run the check for the job and rerun it after
every fix:

| Job | Done when |
|---|---|
| Web code change | Build and tests pass, and the app's login route responds |
| Mobile or desktop code change | Build passes; trying the login needs a device, so report it as waiting on the developer |
| Tenant-only change | The re-fetch shows the new value |
| Feature | The installed SDK skill's Verify section passes. If it has none, state the manual check as waiting on the developer |
| SDK upgrade | Build passes, and no API the migration guide removes is left |
| Fix an error | The failing step now succeeds |
| Audit | The scan reruns after the fixes |

When a check needs the developer, such as entering an OTP for MFA, give the
exact steps and report it as waiting on them, never as done.

## 7. Report

- **Changed:** files and tenant settings.
- **Checked:** each command with its output, unedited.
- **Still to do:** anything not finished.
- **Waiting on you:** steps only the developer can take.
