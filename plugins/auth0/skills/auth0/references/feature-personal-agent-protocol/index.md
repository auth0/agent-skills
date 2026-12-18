# Personal Agent Protocol (PAP / Poppy)

Lets a user's personal AI agent discover an app, call its APIs, and act on the
user's account after the user consents. The app is the protocol's **Company**;
the agent is an external OAuth client. Poppy is the protocol's new name.
Specification: https://personalagentprotocol.org/docs/1.0/spec (draft).

This reference covers the app side. Keep ordinary human login on the app's
existing Auth0 SDK. For SDK calls, config and errors, read the per-SDK file
(see "Per-SDK reference").

## Beta limits (check before promising anything)

- **Tenant enablement.** Poppy is a beta on an approved tenant (US-5 first).
  Confirm enablement before configuring account sign-in or browser joining; a
  rejected field means the tenant lacks the feature, not that the call is wrong.
- **Beta releases only.** Poppy support ships on the npm `beta` tag, not
  `latest`: `@auth0/nextjs-auth0` 4.34.0-beta.0, `@auth0/auth0-express` and
  `@auth0/auth0-express-api` 1.1.0-beta.0, `@auth0/auth0-server-js`
  1.18.0-beta.0 and `@auth0/auth0-api-js` 1.8.0-beta.0 are the first. The
  `latest` releases have no Poppy APIs. Install from the `beta` tag and pin the
  exact version, since Poppy can change without a major release. The CLI
  commands (`auth0 poppy setup`, `config` and `doctor`, `auth0 agents register`
  and `unregister`) ship in Auth0 CLI v1.41.0-beta.0 as Experimental. Run
  `auth0 poppy --help` before using the CLI and use only the commands and flags
  it lists. For the SDKs, use the calls in the per-SDK file (see "Per-SDK
  reference").
- **Protocol 1.0 everywhere.** The released SDKs and the CLI target Poppy 1.0:
  `poppy.json` uses snake_case keys and `"protocol_version": "1.0"`. The web
  SDKs serve your `poppy.json` as written, so publish the file the CLI wrote
  without converting it. The API SDKs refuse a `Poppy-Session` request that has
  no `Poppy-Version` header, or whose major version differs from the one they
  serve (`1.0` by default, which also accepts `1.1`). Changing a version string
  does not upgrade a verifier.
- **Out of scope for the beta:** device or mediated sign-in, Conversations,
  payment and push extensions, agent self-registration, partial consent
  (consent is all or nothing). MCP support is unconfirmed; advertise an MCP
  interface only after verifying it. DPoP is not required; keep an existing
  DPoP policy.

## Choose the channels

An app exposes either or both, independently:

- **API:** agents call the app's OpenAPI over HTTPS. Signed-out (guest) calls need
  only the `Poppy-Session` header; account calls also need an OAuth access token.
- **Browser join:** the agent's headless browser joins the customer's session
  through Auth0's hosted page and the app's `initiate_login_uri`.

Advertise only what the app implements.

## Workflow

1. **Plan the tenant change, then ask.** Run `auth0 poppy setup --company-domain
   <host> --api <audience> --app "<name>" --dry-run`. Show the plan and apply it
   only after the developer agrees; some settings affect every app in the tenant
   (issuer in authorization responses, the resource parameter profile, the Company
   domain). Without the command, make the same settings through the Management
   API from the docs. Do not change an unrelated default audience to make setup pass.
2. **Register the agents the app allows.** A beta app accepts only registered
   agents. Use `auth0 agents register <agent CIMD URL>` when the installed CLI
   has it. Otherwise: `POST /api/v2/clients/cimd/register` with only
   `external_client_id`, then `POST /api/v2/agents` with the returned `client_id`,
   then `POST /api/v2/client-grants` with `subject_type: "user"` and an explicit
   scope list (omitting `subject_type` defaults to `client`). Keep the external
   CIMD URL, the internal Auth0 client ID and the agent principal ID distinct.
   Registration and a grant do not sign a customer in or replace their consent.
3. **Publish discovery.** Serve `/.well-known/poppy.json` and
   `/.well-known/oauth-protected-resource` publicly on the Company origin: GET (the
   Express SDK also answers HEAD), no auth, no redirects, no cookies. Derive both
   from one config source so issuer, origin, audience and scopes cannot drift. Keep the issuer exactly as
   published, including its trailing slash.
4. **Wire the app with the installed SDK.** API: verify each request with the
   SDK's Poppy verifier, set its public origin to the API's real https origin and,
   to refuse ended Sessions, add a shared session store (optional). Browser: use the web SDK's Poppy option so
   it serves discovery and accepts the hand-off. Read the per-SDK file for the calls
   (see "Per-SDK reference").
5. **Verify** (below). Never report success from a mock that returns "signed in".

## Rules that fail silently when missed

- **A Session is not an account.** A valid `Poppy-Session` proves which agent and
  pseudonymous user are calling, nothing more. Its `sub`, session ID and agent ID
  are not Auth0 account subjects; never look up or change account data from them.
  Take account identity only from a validated access token for the right audience.
- **Bind the token to the Session.** The token's client must match the Session's
  agent, and the Session's token hash must match the token. Reject mismatches even
  when each signature is valid. Without an SDK, verify the `poppy_dlg` delegation
  against the agent's metadata and JWKS, then the Session JWT with its delegated
  key; decoding is not verification.
- **Guests need no access token.** Key guest state (a cart, say) by the Session
  key, never a bare session ID: `poppy.key` in the server-js, Express and API SDKs
  (one formula, so a website and its API share it). Next.js gives none: see its
  file. A route that is publicly discoverable still requires a verified Session
  unless it is plain public.
- **Anonymous tokens are not accounts.** A guest cart with an anonymous token needs
  the web app's anonymous sessions on, the API's anonymous-user policy set to
  `require_client_grant`, and a client grant for anonymous users. Such a token can
  carry claims and scopes; require a signed-in state and a user `sub` before any
  account change.
- **Enforce scopes on the server.** Return 401 with a sign-in challenge when an
  account is needed, 403 when a granted scope is missing. In the browser, a
  signed-in agent passes the web SDK's login checks with the full account: check
  the agent context's `scopes` before each action, or set `web.unscoped: true` in
  `poppy.json`. Auth0 narrows those scopes to the agent's only when the login asks
  for the join's audience, and an Action can still add scopes.
- **Use the public https origin.** The Session signs the request URL. Behind a
  proxy, tunnel or gateway, configure the fixed public origin and original path;
  never infer them from forwarded headers. Agents refuse non-https hosts, so local
  work needs a tunnel with a reserved hostname, and `localhost` certificates do
  not make an app reachable. A mismatch shows up as `invalid_session`.
- **Browser join mutates nothing on GET.** The join issues a short-lived one-use code
  and a browser-bound cookie; the agent authorizes it; the browser's POST consumes
  it. Tokens never pass through the browser. Keep agent and human sessions apart:
  in the SDKs a guest has its own cookie and store, and a signed-in agent is a
  normal session with the agent in `act`; without an SDK, use separate cookies and
  stores. A signed-in join needs the `poppy:browser-sign-in`
  scope; a narrow API scope must not silently become full website access. A
  signed-in join clears earlier human-login credentials so they cannot restore
  access after the agent signs out.
- **A guest join can sign a person out.** The spec says a guest join SHOULD keep
  the browser's own login. Auth0 refuses a guest join in a browser signed in to
  an account (a `session_conflict` page on Auth0's domain). When the app's own
  session outlived Auth0's, the Auth0 web SDKs (Next.js, Express, Server.js) end
  that session, a person's or a signed-in agent's, so the agent never acts with
  an account it was not approved for. Tell the developer a guest join can sign
  the person out of the app, and keep the SDK's session isolation as it is.
- **MFA and Actions.** Complete MFA and consent at the customer's original sign-in;
  the later hand-off must not prompt. In post-login Actions, key the exemption on
  `event.session.actor`, the exact web app ID and an allowlist of registered
  agents. `event.agent` alone is not enough, and the allowlist never comes from
  hand-off query parameters. Test an ordinary human login after the change.
- **Ending access is several operations.** Session end, browser logout, grant
  removal and refresh-token revocation are separate. Deleting an agent principal
  does not remove its CIMD client, grants or refresh tokens, and an issued JWT stays
  valid until it expires. For immediate denial, mark the session ended in the
  store (keep the record; deleting it lets the key restart) and check it on every
  request.
- **Never print secrets.** Client secrets, Management API tokens and signing keys
  stay in environment variables.

## Verify

1. `curl -i` both discovery documents: 200, JSON, no `Set-Cookie`. The issuer's
   `/.well-known/oauth-authorization-server` must list the Company origin in
   `protected_resources`. If it is `null`, real agents refuse the app at discovery.
2. Run `auth0 poppy doctor <host>` when the installed CLI has it.
3. Call the app as a guest (Session only) and as a signed-in agent; expect 200,
   then 401 on an account route without a token, and 403 for a missing scope.
4. Use the Poppy Playground's Protocol Debugger (https://poppyplayground.dev) for a
   real agent walk-through of discovery, the Session header, sign-in and browser
   join. It needs no LLM.
5. Confirm ordinary human login still works.

Only a registered agent on an enabled tenant can finish the browser hand-off, so
say so when it was not tested.

## Per-SDK reference

Get the exact calls from the per-SDK file below. `Read:` the file for the SDK in
`package.json`. Each file carries that SDK's Poppy option, the calls an app makes,
the errors, and the gotchas. Implement directly from it: do NOT fetch from GitHub,
grep `node_modules` or `.d.ts` files, or web-search to re-derive names.

| SDK | Channel | Beta to pin | Read this file |
|---|---|---|---|
| `@auth0/auth0-server-js` | Browser join (any Node.js website) | `1.18.0-beta.0` | `Read: references/feature-personal-agent-protocol/auth0-server-js.md` |
| `@auth0/auth0-api-js` | API (any Node.js API) | `1.8.0-beta.0` | `Read: references/feature-personal-agent-protocol/auth0-api-js.md` |
| `@auth0/auth0-express` | Browser join (Express website) | `1.1.0-beta.0` | `Read: references/feature-personal-agent-protocol/auth0-express.md` |
| `@auth0/auth0-express-api` | API (Express API) | `1.1.0-beta.0` | `Read: references/feature-personal-agent-protocol/auth0-express-api.md` |
| `@auth0/nextjs-auth0` | Browser join (Next.js) | `4.34.0-beta.0` | `Read: references/feature-personal-agent-protocol/nextjs-auth0.md` |

Only these five packages have Poppy support in the beta. If the app has no Auth0
SDK yet, use the one for its stack: `@auth0/nextjs-auth0` for Next.js,
`@auth0/auth0-express` for an Express website, `@auth0/auth0-express-api` for an
Express API. Use `@auth0/auth0-server-js` or `@auth0/auth0-api-js` only for another
Node.js framework. If its website or API already uses another Auth0 SDK (for
example `express-openid-connect`), or it is in another language, say that Poppy is
not available there yet: do not add a second Auth0 SDK next to it. Do not invent
calls. An app with both a website and an API reads one file for each.

**The beta to pin is the first release with Poppy.** The `latest` release of each
package has no Poppy API. If the version in `package.json` is below the pin, or is a
range whose lower bound is below it, install the pinned beta with an exact save, for
example `npm i -E @auth0/nextjs-auth0@4.34.0-beta.0`. Leave a version at or above
the pin as it is.

### Scope - do this, then stop

The deliverable is the **application code**, written from the per-SDK file. Write
it early; do not spend the task investigating:

- Trust the per-SDK file's names. They are the shipped beta API. Inspect the
  installed package only if a specific line you wrote fails to compile, and then
  only that line.
- Do the tenant steps in the workflow above only when the developer agrees. If
  they are not done, write the code against the settings already in the
  environment and say what is left.
- The CLI is not an SDK: see the Auth0 CLI beta release
  https://github.com/auth0/auth0-cli/releases/tag/v1.41.0-beta.0 for
  `auth0 poppy setup`, `config` and `doctor`, and `auth0 agents register` and
  `unregister`.
