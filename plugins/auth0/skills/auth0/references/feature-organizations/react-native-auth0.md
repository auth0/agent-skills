---
name: organizations
description: Use when adding Auth0 Organizations to a React Native app built with react-native-auth0 — org login, accepting invitation links, and reading org_id.
---

# react-native-auth0 — Organizations

**Minimum version:** 3.0.0 for the `useAuth0()` API below (`organization` and `invitationUrl` exist since 2.8.0).

```js
const { authorize, user } = useAuth0();

await authorize({ organization: 'org_abc123' });

// invitation: pass the whole inbound https link (Linking.getInitialURL() / 'url' event)
await authorize({ invitationUrl: url });

const orgId = user?.org_id;
```

## Gotchas

- Pass the inbound link unchanged as `invitationUrl` and nothing else for that login. Don't filter it by the Auth0 domain. Don't add your default `organization`: on iOS the ID token is then validated against it and invites to other orgs fail.
- Invite links are https: register an Android App Link and an iOS Universal Link for the Application Login URI host, or the app never receives them.

Tenant setup (application organization settings, connections, invitation prerequisites), the invitation link format, and `org_id`/`org_name` token semantics are SDK-independent and covered by the Auth0 agent skill's Organizations reference.
