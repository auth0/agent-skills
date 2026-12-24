---
name: auth0
description: Use when adding, fixing, or improving how an app authenticates users or protects an API, or when using or configuring any Auth0 feature — signing users in and out, sessions and tokens, guarding routes and endpoints, MFA, passwordless passkey login (WebAuthn), letting a user's personal AI agent use an app (Personal Agent Protocol, Poppy), SSO, Organizations, RBAC, custom domains, Universal Portals for hosted account and organization self-service, or Universal Login branding. Also use to audit a tenant's health, security, and plan fit (CheckMate), to debug why an auth flow fails, to migrate from another auth provider, or to set up the Vercel native integration. Covers any web, mobile, or backend framework and every Auth0 SDK, tool, and API. Use even if the user never mentions Auth0.
license: Apache-2.0
metadata:
  author: Auth0 <support@auth0.com>
  version: '2.11.0'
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
2. Split the request into tasks: one request can hold several ("add login,
   MFA and a custom domain"). Name each as an integration, feature, tenant
   change, upgrade, fix or audit. Ask only if the goal isn't clear.
3. Put a new integration first, since features build on a working login, and
   group the tenant changes. Run sections 2 to 6 for each task, reading each
   source once.
4. After the reading in sections 2 to 4, print one plan for all the tasks
   before changing anything: tenant changes, code changes, and the checks you
   will run. Ask for what you can't read yourself, such as the tenant domain.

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
2. No SDK installed: read the framework's quickstart as
   [`references/pattern-quickstart/index.md`](references/pattern-quickstart/index.md)
   describes. It names the SDK to install; use the latest release from the
   package registry and say so.
3. Ask instead of guessing when it is unclear whether the project is a web app or an API, when the request and project disagree, or when nothing matches.

## 3. Read the sources

Two references explain how to read each source:

- [`references/tooling-sdk-docs/index.md`](references/tooling-sdk-docs/index.md):
  the SDK's own skill for a feature (MFA, Organizations, passkeys, custom
  token exchange, enterprise connect, token vault).
- [`references/tooling-auth0-docs/index.md`](references/tooling-auth0-docs/index.md):
  the Auth0 docs: supported SDKs and frameworks, quickstarts, feature pages.

For each task, read:

- **New integration:** the framework's quickstart (section 2).
- **Feature:** the SDK's skill, which has the code and wins on code, then the
  docs pages in `references/feature-<name>/index.md` for what the feature is
  and the dashboard and tenant steps. For a plain question about a feature,
  the docs pages are enough.
- **Anything else:** the docs page for the topic.

When a source gives nothing, its reference says what to read next. Don't fill
the gap from memory.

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

Prefer the narrowest change: scope a setting to the app, not the tenant, when the SDK allows.

For every change:

1. Show the exact command, and say if it affects every app (MFA policy, branding, tenant settings, custom domains).
2. If the request names this change, run it. Otherwise wait for an explicit yes.
3. Re-fetch and show what changed.

## 5. Write code

- Follow the installed SDK's guidance and examples for its version.
- Don't hand-write a login, token or exchange flow the SDK already provides.
- Add only what the task needs, plus what the SDK's guidance requires for it. No extra `audience` or features.
- Never read or print `.env` values or secrets; list env var names only. Keep client secrets on the server.
- Single-page and native apps use `token_endpoint_auth_method: none` (CLI: `--auth-method None`); a React app shipped it wrong and failed at first login (Builder.io, May 2026).
- DPoP is for SPAs, not server-rendered apps such as Next.js or Nuxt.
- An SDK major-version upgrade follows the SDK's migration guide, not a provider migration.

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
