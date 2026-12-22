---
name: passkeys
description: Use when adding passkey sign-up/sign-in or passkey enrollment to an Android app built with Auth0.Android — signup, login, and adding a passkey to a signed-in account with Credential Manager.
---

# Auth0.Android — Passkeys

**Minimum version:** 3.8.0 (signup/login public on `AuthenticationAPIClient` since 3.2.0; My Account enrollment since 3.8.0). Passkeys run only on Android 9 (API 28) or later, although the SDK's own minSdk is lower (21 in 3.x, 26 in 4.x).

Native apps use the SDK's passkey API: Auth0 challenge, then an AndroidX Credential Manager ceremony, then `signinWithPasskey` (or `MyAccountAPIClient.enroll`) with the credential. The app declares the Credential Manager and Gson dependencies itself.

## Flows

```groovy
// app/build.gradle: not provided by the Auth0 SDK
implementation "androidx.credentials:credentials:<version>"
implementation "androidx.credentials:credentials-play-services-auth:<version>"
implementation "com.google.code.gson:gson:<version>"   // the app calls Gson() directly
```

```kotlin
import androidx.credentials.CreatePublicKeyCredentialRequest
import androidx.credentials.CreatePublicKeyCredentialResponse
import androidx.credentials.GetCredentialRequest
import androidx.credentials.GetPublicKeyCredentialOption
import androidx.credentials.PublicKeyCredential
import com.auth0.android.authentication.AuthenticationAPIClient
import com.auth0.android.myaccount.MyAccountAPIClient
import com.auth0.android.request.PublicKeyCredentials
import com.google.gson.Gson

// Inside a coroutine; `account`, `context`, `credentialManager` and `credentialsManager` already exist.
val authentication = AuthenticationAPIClient(account)

// Login (signup: authentication.signupWithPasskey(userData, "{realm}").await() + CreatePublicKeyCredentialRequest/createCredential)
val challenge = authentication.passkeyChallenge("{realm}").await()
val result = credentialManager.getCredential(
    context, GetCredentialRequest(listOf(GetPublicKeyCredentialOption(Gson().toJson(challenge.authParamsPublicKey)))))
val authResponse = Gson().fromJson(
    (result.credential as PublicKeyCredential).authenticationResponseJson, PublicKeyCredentials::class.java)
val credentials = authentication.signinWithPasskey(challenge.authSession, authResponse, "{realm}")
    .setScope("openid profile email offline_access")
    .validateClaims()
    .await()
credentialsManager.saveCredentials(credentials)

// Enrollment (signed-in user)
val apiCreds = credentialsManager.awaitApiCredentials(
    audience = "https://YOUR_CUSTOM_DOMAIN/me/", scope = "create:me:authentication_methods")
val myAccount = MyAccountAPIClient(account, apiCreds.accessToken)
val enrollment = myAccount.passkeyEnrollmentChallenge().await()
val created = credentialManager.createCredential(
    context, CreatePublicKeyCredentialRequest(Gson().toJson(enrollment.authParamsPublicKey))) as CreatePublicKeyCredentialResponse
val method = myAccount.enroll(
    Gson().fromJson(created.registrationResponseJson, PublicKeyCredentials::class.java), enrollment).await()
```

## Gotchas

- Chain `.validateClaims()` on every `signinWithPasskey`. Without it the SDK skips ID-token validation and only logs a warning.
- There is no signup-completion call. After `signupWithPasskey` and `createCredential`, finish with `signinWithPasskey(signupChallenge.authSession, <created.registrationResponseJson parsed into PublicKeyCredentials, as in enrollment>, "{realm}")`, not the login challenge.
- Never `saveCredentials` the `/me/` token; it replaces the user's login credentials. `awaitApiCredentials` stores it per audience.
- Passkey sign-in requests `openid profile email` by default, which issues no refresh token. Call `.setScope("openid profile email offline_access")` if the user may enroll later, or `awaitApiCredentials` fails with `NO_REFRESH_TOKEN`.
- Set the app's package name and SHA-256 fingerprint in the application's Device Settings; Auth0 hosts `assetlinks.json`.
- With identifier verification on the connection (4.2.0+), the signup challenge has `verificationRequired`. Pass `verification = mapOf(PasskeyVerificationMethod.EMAIL to code)` and `verificationRequired = challenge.verificationRequired.orEmpty()` to `signinWithPasskey`.

Tenant passkey setup (custom domain, passkey grant, connection settings, device settings), the shared protocol and the My Account enrollment prerequisites are SDK-independent and covered by the Auth0 agent skill's passkeys reference.
