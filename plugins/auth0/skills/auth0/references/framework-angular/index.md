
# Auth0 Angular Integration

Add authentication to Angular applications using `@auth0/auth0-angular`. The
SDK-specific guidance — wiring, the route guard, the HTTP interceptor, and the
gotchas — ships with the SDK so it always matches the installed version. This
file covers getting that guide and setting up the Auth0 tenant.

For Ionic or Capacitor apps, use the `ionic-angular` integration instead. For
AngularJS (1.x), this SDK does not apply.

## 1. Install the SDK

If `package.json` already lists `@auth0/auth0-angular`, keep that version and
skip this step. Otherwise:

```bash
npm install @auth0/auth0-angular
```

## 2. Open the SDK's integration guide

Open `node_modules/@auth0/auth0-angular/skills/SKILL.md` and follow it for all
SDK code. It covers standalone and NgModule apps, and links to the SDK's
examples for features such as MFA, Organizations, and Passkeys.

If that file doesn't exist (SDK versions that don't ship it yet), fetch
https://raw.githubusercontent.com/auth0/auth0-angular/main/skills/SKILL.md
instead. That copy tracks the latest release, so if the installed version is
older than its `library_version`, confirm an API exists in the installed
package before using it.

## 3. Create the Auth0 application (if the user doesn't have one)

The app must be a **Single Page Application** with no client secret. Use the
app's origin for the callback, logout, and web-origin URLs — `ng serve` defaults
to `http://localhost:4200`; add the production origin too when known.

```bash
auth0 apps create \
  --name "${PWD##*/}-angular" \
  --type spa \
  --auth-method None \
  --callbacks "http://localhost:4200" \
  --logout-urls "http://localhost:4200" \
  --origins "http://localhost:4200" \
  --web-origins "http://localhost:4200" \
  --metadata "created_by=agent_skills" \
  --json-compact
```

Take `client_id` from the output, and the tenant domain from the active tenant
(`auth0 tenants list`). Write both to `src/environments/environment.ts` — Angular
reads config from environment files, not `.env`. Domain and client ID are
public values, so they are safe to commit.

If the app also calls an API, create or reuse an Auth0 API and use its
identifier as the `audience` in the SDK config.
