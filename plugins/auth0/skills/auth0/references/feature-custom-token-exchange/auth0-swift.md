---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to an iOS or macOS app built with Auth0.swift — exchanging a partner token and storing the resulting credentials.
---

# Auth0.swift — Custom Token Exchange

**Minimum version:** 2.14.0 (`organization:` from 2.16.0). The snippet is for 3.x.

```swift
import Auth0

func exchange(partnerToken: String) async throws {
    let credentialsManager = CredentialsManager(authentication: Auth0.authentication())

    let credentials = try await Auth0
        .authentication()
        .customTokenExchange(subjectToken: partnerToken,
                             subjectTokenType: "urn:acme:legacy-token",
                             audience: "https://api.example.com",
                             scope: "openid profile email")
        .validateClaims()   // 3.0.0+: validate the returned ID token (opt-in)
        .start()
    try credentialsManager.store(credentials: credentials)
}
```

## Gotchas

- In 3.x `store(credentials:)` throws and returns nothing: write `try credentialsManager.store(credentials:)`. `_ = credentialsManager.store(...)` is 2.x code and doesn't compile on 3.x.
- Don't copy the SDK's own DocC or example `subjectTokenType: "urn:ietf:params:oauth:token-type:jwt"`; `urn:ietf` is reserved.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), `subject_token_type` rules, and CTE error codes are SDK-independent and covered by the Auth0 agent skill's Custom Token Exchange reference.
