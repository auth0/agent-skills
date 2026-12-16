---
name: organizations
description: Use when adding Auth0 Organizations to an iOS/macOS app built with Auth0.swift — org login, accepting invitation links, and reading org_id.
---

# Auth0.swift — Organizations

**Minimum version:** 1.34.0 (`.organization` and `.invitationURL` are in 1.32.0, `credentialsManager.user` in 1.34.0). The snippet uses the 3.x `credentialsManager.userProfile()`; on 1.34-2.x read the `credentialsManager.user` property instead.

```swift
Auth0.webAuth()
    .organization("org_abc123")
    .start { result in
        guard case .success(let credentials) = result else { return }
        try? credentialsManager.store(credentials: credentials) // returns Bool on 1.x/2.x
        // read the profile only here, after the store: start() returns before this callback runs
        let profile = try? credentialsManager.userProfile()
        let orgId = profile?.customClaims?["org_id"] as? String
    }

// or, to accept an invitation (the https Universal Link that opened the app); only one login is active at a time
Auth0.webAuth()
    .invitationURL(url)
    .start { result in /* same handling as above */ }
```

## Gotchas

- Use `.organization(_:)` and `.invitationURL(_:)`, never `.parameters(["organization": …, "invitation": …])`.
- For an invite, use `.invitationURL(url)` alone. Chaining your default `.organization(...)` with it makes ID-token validation expect the default while the request carries the link's org, so invites to other orgs fail.
- Read `org_id` via `credentialsManager.userProfile()` (3.x), not by Base64-decoding the ID token.
- Invitation links are https only. The app needs a Universal Link for the Application Login URI host.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
