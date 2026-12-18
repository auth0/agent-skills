---
name: mfa
description: Use when adding MFA to an Android app built with Auth0.Android — detecting mfa_required, enrolling, challenging, and verifying factors through the MFA client.
---

# Auth0.Android — MFA

**Minimum version:** 3.13.0 (`mfaClient()` landed in 3.13.0; the old `AuthenticationAPIClient` MFA methods were deprecated in 3.14.0 and removed in 4.0.0). Early Access: enable the MFA grant type in Dashboard → Applications → Advanced Settings → Grant Types.

API-driven MFA (Flexible Factors Grant). Snippets are Kotlin.

## Flow

`login()` fails with `AuthenticationException`; `setAudience` and `setScope` are builder methods on the returned request:

```kotlin
authentication.login("user@example.com", "password", "Username-Password-Authentication")
    .setAudience("https://api.example.com")
    .setScope("openid profile email")
    .validateClaims()
    .start(object : Callback<Credentials, AuthenticationException> {
        override fun onFailure(exception: AuthenticationException) {
            if (exception.isMultifactorRequired) {
                val mfaToken = exception.mfaRequiredErrorPayload?.mfaToken
                val requirements = exception.mfaRequiredErrorPayload?.mfaRequirements
                // requirements?.enroll -> no factors yet; requirements?.challenge -> enrolled
            }
        }
        override fun onSuccess(credentials: Credentials) { }
    })
```

`authentication.mfaClient(mfaToken)` returns the MFA client; calls take a `Callback` or `.await()`.

```kotlin
val mfaClient = authentication.mfaClient(mfaToken)
val authenticator = mfaClient
    .getAuthenticators(factorsAllowed = requirements?.challenge.orEmpty().map { it.type })
    .await().first()
val credentials = if (authenticator.authenticatorType == "otp") {
    mfaClient.verify(MfaVerificationType.Otp(otp = userEnteredCode)).await() // OTP: no challenge
} else {
    val challenge = mfaClient.challenge(authenticatorId = authenticator.id).await()
    mfaClient.verify(MfaVerificationType.Oob(oobCode = challenge.oobCode!!, bindingCode = userEnteredCode)).await()
}
```

- `getAuthenticators(factorsAllowed)` → `List<Authenticator>` (`id`, `authenticatorType`). If `challenge` is empty, enroll instead.
- `enroll(MfaEnrollmentType.Phone("+1…") | .Email("…") | .Otp | .Push)` → sealed `EnrollmentChallenge`; `when`-branch to `TotpEnrollmentChallenge` (`secret`, `barcodeUri`, `recoveryCodes`) or `OobEnrollmentChallenge` (`oobCode`, `bindingMethod`).
- `verify(MfaVerificationType.Otp | .Oob(oobCode, bindingCode) | .RecoveryCode(code))` → `Credentials`.

## Gotchas

- `challenge()` always requests an out-of-band challenge (it sends `challenge_type: oob`), so challenge only an enrolled SMS, voice, email or push factor before `verify`; the challenge delivers the code. Verify an enrolled `otp` factor directly with `MfaVerificationType.Otp` (Auth0 lets OTP skip the challenge). A just-enrolled factor verifies with its enrollment response.
- Type the enroll callback as `Callback<EnrollmentChallenge, MfaEnrollmentException>` and `when`-branch inside; `Callback<TotpEnrollmentChallenge, …>` does not compile.
- Errors (`MfaListAuthenticatorsException`, `MfaEnrollmentException`, `MfaChallengeException`, `MfaVerifyException`): branch on `code`, not `description`: `invalid_token` (MFA token expired, restart login), `invalid_grant` / `invalid_oob_code` / `invalid_binding_code` (wrong or expired code), `enrollment_conflict`, `unsupported_challenge_type`.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
