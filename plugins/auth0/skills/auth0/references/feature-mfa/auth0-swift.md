---
name: mfa
description: Use when adding MFA to an iOS or macOS app built with Auth0.swift — detecting mfa_required, enrolling, challenging, and verifying factors through the MFA client.
---

# Auth0.swift — MFA

**Minimum version:** 2.17.0 (the `MFAClient` flexible-factors API landed in 2.17.0; the legacy `AuthenticationClient` MFA methods were removed in 3.0.0, so on 3.x this is the only MFA API).

API-driven MFA. `Auth0`, `MFAClient`, and all MFA types ship in the single `Auth0` module (`import Auth0`).

## Flow

`login` fails with `AuthenticationError`; check `isMultifactorRequired` and read `mfaRequiredErrorPayload`:

```swift
Auth0.authentication()
    .login(usernameOrEmail: email, password: password,
           realmOrConnection: "Username-Password-Authentication",
           audience: "https://api.example.com", scope: "openid profile email")
    .start { result in
        guard case .failure(let error) = result, error.isMultifactorRequired,
              let payload = error.mfaRequiredErrorPayload else { return }
        let mfaToken = payload.mfaToken
        // payload.mfaRequirements.enroll / .challenge: [MFAFactor]? (optional), each with .type
    }
```

`Auth0.mfa()` (or `Auth0.mfa(session:)`) returns an `MFAClient`. Calls return a `Requestable`: finish with `.start { result in }`, `try await .start()`, or the Combine publisher from `.start()`.

```swift
.getAuthenticators(mfaToken: String, factorsAllowed: [String])  // [Authenticator]: .id, .type, .authenticatorType, .active, .oobChannel?, .name?
.enroll(mfaToken: String)                       // OTP -> .secret, .barcodeUri, .recoveryCodes?
.enroll(mfaToken: String, phoneNumber: String)  // SMS / voice
.enroll(mfaToken: String, email: String)        // email
.challenge(with authenticatorId: String, mfaToken: String)  // MFAChallenge: .challengeType, .oobCode, .bindingMethod?
.verify(otp: String, mfaToken: String)                      // -> Credentials
.verify(oobCode: String, bindingCode: String?, mfaToken: String)
.verify(recoveryCode: String, mfaToken: String)
```

## Gotchas

- `challenge(with:mfaToken:)` always requests an out-of-band challenge (it sends `challenge_type: oob`), so challenge only an enrolled SMS, voice, email or push factor before `verify`; the challenge delivers the code. Verify an enrolled `otp` factor directly with `verify(otp:mfaToken:)` (Auth0 lets OTP skip the challenge). A just-enrolled factor verifies with its enrollment response.
- Errors (`.code`, `.statusCode`, `.isNetworkError`, `.isRetryable`): `MfaListAuthenticatorsError`, `MfaEnrollmentError`, `MfaChallengeError`, `MFAVerifyError`; at login, `isMultifactorRequired`, `isMultifactorEnrollRequired`, `isMultifactorCodeInvalid`, `isMultifactorTokenInvalid`.

Tenant MFA setup, the step-up protocol values (`acr_values`, `max_age=0`), `amr` claim values, and MFA error codes are SDK-independent and covered by the Auth0 agent skill's MFA reference.
