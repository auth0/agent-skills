---
name: passkeys
description: Use when adding passkey sign-up/sign-in to a Python web app built with auth0-server-python — Universal Login passkeys, or the passkey challenge and signin_with_passkey methods for passkeys in the app's own UI.
---

# auth0-server-python — Passkeys

**Minimum version:** 1.0.0b13 (`verification` for identifier verification: 1.0.0b20).

With Universal Login passkeys enabled on the connection, the existing `start_interactive_login` flow needs no change. For passkey sign-up/sign-in inside the app's own UI, use the passkey methods: the server issues the challenge and runs the token exchange, and the browser must run the WebAuthn ceremony (the SDK doesn't).

```python
from auth0_server_python.auth_types import PasskeyUserProfile, PasskeyAuthResponse

store_options = {"request": request, "response": response}

# signup start (login: await server_client.passkey_login_challenge(connection=CONNECTION))
ch = await server_client.passkey_signup_challenge(
    user_profile=PasskeyUserProfile(email=email), connection=CONNECTION)
browser_options = ch.authn_params_public_key.model_dump(mode="json", by_alias=True)
# keep ch.auth_session for the completion request; the browser base64url-decodes challenge/user.id,
# runs navigator.credentials.create() (login: .get()) and posts back id, rawId, type and the
# base64url string fields of response (clientDataJSON + attestationObject, or authenticatorData/signature/userHandle)

# completion
result = await server_client.signin_with_passkey(
    auth_session=auth_session,
    authn_response=PasskeyAuthResponse(**credential_json),
    connection=CONNECTION,
    store_options=store_options,
)  # session persisted; result.state_data holds the raw tokens
```

## Gotchas

- Dump `authn_params_public_key` with `by_alias=True`. Snake_case keys are ignored by `navigator.credentials`.
- `result.state_data` contains the raw tokens. Never return it in a response or log it.
- The challenge methods send only `client_secret`. A client configured with only `client_assertion_signing_key` can't call them.
- Identifier verification at sign-up is Early Access. On 1.0.0b20+, when the signup challenge returns `verification_required`, pass `verification={"email": code}` to `signin_with_passkey`.

Tenant passkey setup (custom domain, passkey grant, connection settings, device settings), the shared protocol and the My Account enrollment prerequisites are SDK-independent and covered by the Auth0 agent skill's passkeys reference.
