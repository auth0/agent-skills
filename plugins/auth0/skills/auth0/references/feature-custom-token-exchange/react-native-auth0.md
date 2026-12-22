---
name: custom-token-exchange
description: Use when adding Custom Token Exchange (exchanging an external or legacy token for Auth0 tokens) to an app built with react-native-auth0 — signing the user in with the exchanged token through the hook or the Auth0 class.
---

# react-native-auth0 — Custom Token Exchange

**Minimum version:** 5.4.0.

Options are camelCase. The `useAuth0()` hook stores the credentials and updates `user`.

```tsx
import { Button } from 'react-native';
import { useAuth0 } from 'react-native-auth0';

function PartnerSignIn({ externalToken }: { externalToken: string }) {
  const { customTokenExchange } = useAuth0();

  const signIn = async () => {
    await customTokenExchange({
      subjectToken: externalToken,
      subjectTokenType: 'urn:acme:legacy-token',
      audience: 'https://api.example.com',
      scope: 'openid profile email',
    });
  };

  return <Button title="Sign in" onPress={signIn} />;
}
```

## Gotchas

- On iOS and Android, `new Auth0({...}).customTokenExchange()` returns `Credentials` but does **not** store them. Prefer the hook; with the class, call `await auth0.credentialsManager.saveCredentials(credentials)`.

Tenant setup (client enablement, the Custom Token Exchange Action and profile), `subject_token_type` rules, and CTE error codes are SDK-independent and covered by the Auth0 agent skill's Custom Token Exchange reference.
