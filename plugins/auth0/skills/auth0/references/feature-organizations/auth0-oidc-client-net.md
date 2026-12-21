---
name: organizations
description: Use when adding Auth0 Organizations to a .NET native app built with Auth0.OidcClient (WPF, WinForms, MAUI, iOS, Android) — org login, accepting invitation links, and reading/enforcing org_id.
---

# Auth0.OidcClient — Organizations

**Minimum version:** `Auth0.OidcClient.Core` 3.2.0.

Org login goes through the anonymous extra-parameters object of `LoginAsync` (lowercase `organization` key). The SDK validates the returned ID token's org and throws `IdTokenValidationException` on a mismatch.

```csharp
var result = await client.LoginAsync(new { organization = "org_abc123" });

// invitation link: the SDK does not parse it; read `organization` and `invitation` from its query string
var invite = await client.LoginAsync(new { organization = inviteOrganization, invitation = inviteTicket });

var orgId = invite.User.FindFirst("org_id")?.Value;
```

## Gotchas

- Don't require the invitation link's host to be the Auth0 domain or its `organization` to equal your default org.
- On iOS/Android, wire the platform's URL/App Link handler for the Application Login URI so the link reaches `LoginAsync`.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
