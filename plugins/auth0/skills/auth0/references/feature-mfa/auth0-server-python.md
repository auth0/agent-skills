---
name: mfa
description: Use when adding MFA or step-up to a Python app built with auth0-server-python — redirect step-up and the no-redirect MFA API (enroll, challenge, verify).
---

# auth0-server-python — MFA

**Minimum version:** 1.0.0b17 (step-up redirect flow needs 1.0.0b15+).

Two flows: step-up via redirect (Flow 1), or the MFA API with no redirect (Flow 2, the main flow). `store_options` is always `{"request": request, "response": response}`.

## Flow 1 — step-up (redirect)

```python
from auth0_server_python.auth_types import StartInteractiveLoginOptions

MFA_ACR = "http://schemas.openid.net/pape/policies/2007/06/multi-factor"

url = await server_client.start_interactive_login(
    StartInteractiveLoginOptions(
        authorization_params={"acr_values": MFA_ACR, "max_age": 0},
        app_state={"returnTo": "/sensitive-action"},
    ),
    store_options=store_options,
)
# issue the redirect to `url` from your framework layer
```

After `complete_interactive_login(str(request.url), store_options=...)`, verify via `get_user()`: `user.get("acr") == MFA_ACR or "mfa" in (user.get("amr") or [])`.

## Flow 2 — MFA API

`get_access_token(store_options=..., scope=...)` returns a stored, unexpired token that covers the requested audience and scope without calling Auth0, so a bare call after login just returns the login token. Request the step-up scope your tenant Action requires MFA for (e.g. `transfer:funds`) and include `offline_access` in the login scope; the refresh then raises `MfaRequiredError` with an **encrypted** `mfa_token` (with no refresh token the call raises `AccessTokenError` instead). Pass it as-is to every `mfa.*` call; do not call `decrypt_mfa_token`.

```python
from auth0_server_python.error import MfaRequiredError

try:
    token = await server_client.get_access_token(store_options=store_options, scope="transfer:funds")
except MfaRequiredError as e:
    mfa_token = e.mfa_token
    # e.mfa_requirements has "enroll" (no factor yet: enroll first) or "challenge" (list, challenge, verify)
```

Methods on `server_client.mfa` (dict args; `store_options` optional, required for MCD):

- `list_authenticators({"mfa_token": mfa_token})` → `list[AuthenticatorResponse]`. All `mfa.*` responses are Pydantic models: use attribute access (`a.id`), never `a["id"]`. Fields: `id`, `authenticator_type` (`"otp"|"oob"`), `oob_channel` (`"sms"|"voice"|"auth0"|"email"|None`), `active`
- `enroll_authenticator({"mfa_token": mfa_token, "factor_type": "otp"|"sms"|"voice"|"email"|"auth0", ...})` — `sms`/`voice` need `phone_number`, `email` needs `email`. OTP returns `OtpEnrollmentResponse` (`barcode_uri`, `secret`, `recovery_codes`); OOB returns `OobEnrollmentResponse` (`oob_code`).
- `challenge_authenticator({"mfa_token": mfa_token, "factor_type": str, "authenticator_id": str})` → `ChallengeResponse` (`oob_code`, `expires_in`). Always challenge an enrolled OTP/OOB authenticator before `verify`, OTP included (`factor_type: "otp"`); a recovery code is never challenged: pass `recovery_code` straight to `verify`. For OOB, `factor_type` comes from the authenticator's `oob_channel`.
- `verify(options, store_options=store_options)` — `options` holds `mfa_token`, `persist`, optional `audience`, and one of `otp`, `oob_code` (+ optional `binding_code`), or `recovery_code`. `store_options` is a separate kwarg.

```python
result = await server_client.mfa.verify(
    {"mfa_token": mfa_token, "otp": otp_code, "persist": True},
    store_options=store_options,
)
```

## Gotchas

- Use the exact method names above (`list_authenticators`, `enroll_authenticator`, `challenge_authenticator`, `verify`); there is no `mfa.get_authenticators` or `mfa.challenge`.
- `persist: True` is required for `verify` to write tokens to the session; without it the session is never updated.
- `result.recovery_code` is non-`None` only on first enrollment or after a recovery-code verify; show it once.
- Push: poll `verify` with `{"mfa_token", "oob_code"}`, backing off on `authorization_pending` / `slow_down`.
- DPoP: if the login was DPoP-bound, pass the same key: `verify({...}, dpop_key=dpop_key)`.
- If `verify()` itself raises `MfaRequiredError` (chained factor), its new `mfa_token` is encrypted too: pass it as-is to the next `mfa.*` call.
- The route that performs the sensitive action must itself call `get_access_token(..., scope=<step-up scope>)` and catch `MfaRequiredError` before running the action.
- `mfa_token` is a bearer credential: never put it in a URL, query string, response body or log. Hand it between requests in a short-lived httpOnly, Secure cookie (not the SDK's transaction/state store; if your cookie helper can't set `Secure`, add `; Secure` to the `Set-Cookie` header yourself) and delete it after a successful verify.
- Return `barcode_uri`, `secret` and recovery codes once in the enrollment response so the client can show the QR code; never persist them in a cookie or session.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
