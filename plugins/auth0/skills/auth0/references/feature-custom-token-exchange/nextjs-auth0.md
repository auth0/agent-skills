---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to an app built with @auth0/nextjs-auth0 — exchanging a partner token in a Route Handler or Server Action.
---

# @auth0/nextjs-auth0 — Custom Token Exchange

**Minimum version:** 4.14.0. A `^4.0.0` range can resolve below it, so confirm the installed version is at least 4.14.0.

`auth0.customTokenExchange` is server-only; call it from a Route Handler or Server Action.

```ts
// app/api/partner-exchange/route.ts
import { NextRequest, NextResponse } from 'next/server';
import { CustomTokenExchangeError } from '@auth0/nextjs-auth0/errors';
import { auth0 } from '@/lib/auth0'; // the app's existing Auth0Client

export async function POST(req: NextRequest) {
  const subjectToken = req.headers.get('authorization')?.replace(/^Bearer\s+/i, '');
  if (!subjectToken) return NextResponse.json({ error: 'missing_token' }, { status: 400 });
  try {
    const result = await auth0.customTokenExchange({
      subjectToken,
      subjectTokenType: 'urn:acme:legacy-token', // must match the tenant profile
      audience: process.env.AUTH0_AUDIENCE,
    });
    // use result.accessToken for server-side calls here
    return NextResponse.json({ ok: true });
  } catch (err) {
    if (err instanceof CustomTokenExchangeError) {
      // Auth0 rejections all arrive as err.code 'exchange_failed'; the Auth0 error is err.cause?.code
      return NextResponse.json({ error: err.cause?.code ?? err.code }, { status: 400 });
    }
    throw err;
  }
}
```

`err.code` is a lowercase string; compare with the `CustomTokenExchangeErrorCode` enum from `@auth0/nextjs-auth0/errors`. Import both from `/errors`: `/server` only re-exports them from 4.26.0. Every error Auth0 returns (`invalid_request`, `too_many_attempts`, `mfa_required`) surfaces as `exchange_failed`; read the Auth0 error from `err.cause?.code`. The option and response types are exported from `@auth0/nextjs-auth0/types`.

## When MFA is required

If the tenant requires MFA for the exchange (policy or `api.multifactor.enable()`), Auth0 returns `mfa_required` with an `mfa_token`. The SDK drops the token: you only get `exchange_failed` with `err.cause?.code === 'mfa_required'`. `auth0.mfa.*` (4.15.0+) needs the encrypted token from `MfaRequiredError`, which `customTokenExchange` never throws, so the MFA flow can't be continued from this error. Return a generic "additional verification required" response with no token or detail, then pick one:

- Skip MFA for these exchanges in the post-login Action. `event.transaction.protocol === 'oauth2-token-exchange'` alone also matches Native Social Login and on-behalf-of exchanges, so also match `event.transaction.subject_token_type` against your profile's type. This weakens the token-theft protection MFA was added for.
- Send the user through interactive login with `auth0.startInteractiveLogin`. Universal Login prompts for MFA only if the tenant MFA policy or a post-login Action also requires it for interactive logins.

Auth0 doesn't support MFA on an exchange that sets an actor or is associated with an Organization.

## Gotchas

- `customTokenExchange` exists on the v4 `Auth0Client`. Use it; never `fetch` `/oauth/token` yourself.
- It doesn't touch the session: `getSession()` won't reflect the exchanged tokens.
- Keep the issued tokens and the subject token on the server. Never return them in the response or pass them as props to Client Components.
- The SDK rejects a `subjectTokenType` shorter than 10 characters, even though the tenant accepts 8.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), `subject_token_type` rules, and CTE error codes are SDK-independent and covered by the Auth0 agent skill's Custom Token Exchange reference.
