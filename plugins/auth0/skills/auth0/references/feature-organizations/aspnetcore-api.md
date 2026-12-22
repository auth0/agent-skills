---
name: organizations
description: Use when enforcing Auth0 Organizations on an ASP.NET Core API built with Auth0.AspNetCore.Authentication.Api — requiring and reading org_id on validated access tokens.
---

# Auth0.AspNetCore.Authentication.Api — Organizations

**Minimum version:** `Auth0.AspNetCore.Authentication.Api` 1.0.0.

This resource-server SDK has no organization option (`Auth0ApiOptions` has only `Domain` and `Audience`). Keep `AddAuth0ApiAuthentication` and enforce `org_id` with a standard authorization policy.

```csharp
builder.Services.AddAuth0ApiAuthentication(builder.Configuration.GetSection("Auth0"));
builder.Services.AddAuthorization(o =>
    o.AddPolicy("AcmeOrg", p => p.RequireClaim("org_id", builder.Configuration["Auth0:OrgId"]!))); // several values allowed

app.MapGet("/api/org/members", () => Results.Ok()).RequireAuthorization("AcmeOrg");
app.MapGet("/api/org/profile", (HttpContext c) => new { org_id = c.User.FindFirst("org_id")?.Value }).RequireAuthorization();
```

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
