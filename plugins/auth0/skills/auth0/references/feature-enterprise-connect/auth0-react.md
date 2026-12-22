---
name: enterprise-connect
description: Use when adding Enterprise Connect (customer-IdP SSO by email domain) to an app built with @auth0/auth0-react — the useEnterpriseConnect hook, work-email login and federated logout.
---

# @auth0/auth0-react — Enterprise Connect

**Minimum version:** 2.26.0

Use the `useEnterpriseConnect()` hook: `isFederatedDomain` to discover, then `loginWithSSO` (a `loginWithRedirect` with `login_hint`). A bare `login_hint` redirect for every email is not Enterprise Connect.

```tsx
import { Auth0Provider, useAuth0, useEnterpriseConnect } from '@auth0/auth0-react';

<Auth0Provider
  domain={import.meta.env.VITE_AUTH0_DOMAIN}
  clientId={import.meta.env.VITE_AUTH0_CLIENT_ID} // the B2B Integration's
  enterpriseConnect // enables config warnings only
  authorizationParams={{ redirect_uri: window.location.origin, scope: 'openid profile email' }}
>
  <App />
</Auth0Provider>

function WorkEmailForm() {
  const { isFederatedDomain, loginWithSSO } = useEnterpriseConnect();
  const onSubmit = async (email: string) => {
    const emailDomain = email.trim().split('@')[1];
    if (emailDomain && (await isFederatedDomain(emailDomain))) {
      await loginWithSSO(email.trim());
    } else {
      // not federated: continue to the app's existing login
    }
  };
  /* … */
}

function SignOut() {
  const { isAuthenticated, logout } = useAuth0();
  return isAuthenticated ? (
    <button onClick={() => logout({ logoutParams: { federated: true, returnTo: `${window.location.origin}/login` } })}>
      Sign out
    </button>
  ) : null; // non-SDK users: the app's existing sign-out
}
```

## Gotchas

- There is no `startEnterpriseLogin`. `isFederatedDomain` is not a top-level export of `@auth0/auth0-react`; it comes only from the hook, takes only the email domain, and reads the tenant domain from the provider. It resolves `false` on failure.
- `Auth0Provider` processes the callback; don't call `handleRedirectCallback` yourself.
- `logout` needs `logoutParams.federated: true`; the SDK default is not federated.

Tenant setup (the B2B Integration, Local Resource Discovery, organizations and SSO tickets), the shared flow and logout rules, and the protocol values (`login_hint`, `org_id`, `federated`) are SDK-independent and covered by the Auth0 agent skill's Enterprise Connect reference.
