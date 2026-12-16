---
name: organizations
description: Use when adding Auth0 Organizations to an Android app built with Auth0.Android — org login, accepting invitation links, and reading org_id.
---

# Auth0.Android — Organizations

**Minimum version:** 3.0.0 for the API below (`withOrganization` and `withInvitationUrl` exist since 2.1.0).

Org login and invitations both go through the `WebAuthProvider` builder.

```kotlin
val account = Auth0.getInstance(context) // reads com_auth0_client_id / com_auth0_domain from strings.xml

WebAuthProvider.login(account)
    .withOrganization("org_abc123")
    .start(context, callback)

// invitation: the https link that opened the app (App Link on your Application Login URI)
intent?.data?.let { uri ->
    WebAuthProvider.login(account)
        .withInvitationUrl(uri.toString())
        .start(context, callback)
}

// in onSuccess(credentials)
val orgId = credentials.user.getExtraInfo()["org_id"] as? String
```

## Gotchas

- Invitation links arrive on your Application Login URI host (https). Register an App Link intent-filter for that host and path, not for the Auth0 domain, and don't drop links whose host isn't the tenant domain.
- Read `org_id` from `credentials.user.getExtraInfo()`, not by Base64-decoding the ID token.
- Keep the domain and client ID in `strings.xml`; don't copy them into Kotlin constants or rewrite `com_auth0_domain`.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
