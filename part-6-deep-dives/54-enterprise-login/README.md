# 54 · OAuth in code, SSO, MFA and scopes

> **In one minute:** Lesson 22 explained the ideas. Here you see the steps: how "Log in with Google" protects itself with **state** and **PKCE**, how the 6-digit codes of an authenticator app are calculated, and what companies mean by "SSO".

<details><summary><b>বাংলায় সহজ করে</b></summary>

**OAuth** হলো valet parking এর চাবি: গাড়ি পার্ক করতে পারবে, কিন্তু ডিকি খুলতে পারবে না। আসল চাবি (password) দিতে হয় না।

**PKCE:** তুমি একটা গোপন শব্দ বেছে তার শুধু ছাপ (hash) পাঠাও। পরে code বদলে token নিতে গেলে আসল শব্দটা দেখাতে হয়। মাঝখানে কেউ code চুরি করলেও শব্দটা জানে না, তাই কাজে লাগে না।

**Authenticator app:** তোমার ফোন আর server একই গোপন key জানে, দুজনেরই ঘড়ি আছে। দুজনেই "key + এখনকার সময়" দিয়ে একই ৬ সংখ্যা বানায়। Internet লাগে না।

**SSO:** অফিসের একটা card দিয়ে সব ঘরে ঢোকা।
</details>

## The authorization code flow, step by step

1. Your app creates `state` (random), `nonce` (random) and a PKCE `verifier` (random), and keeps them in the user's session.
2. It sends the browser to the provider with `state`, `nonce` and `challenge = BASE64URL(SHA256(verifier))`.
3. The user logs in there. You never see the password.
4. The provider sends the browser back with `code` and `state`. **Is the `state` the same as yours?** If not, stop.
5. Your *server* exchanges `code` + `verifier` for tokens.
6. Check the **ID token**: signature (with the provider's public keys, **JWKS**), `iss`, `aud`, `exp` and `nonce`.
7. Create **your own** session. Identify the user by `iss` + `sub`, **not** by email, which can change.

| Protection | Against |
|---|---|
| `state` | Someone logs you in to *their* account (CSRF) |
| PKCE | A stolen code |
| Exact `redirect_uri` | Codes sent to an attacker's address |
| `nonce` | An ID token used again |

Don't use the old **implicit** or **password** flows. For devices without a browser, such as a TV, there's the **device flow**; for service to service, **client credentials**.

Use a library (Authlib) or a finished product: **Keycloak**, Authentik, Auth0, Clerk, Cognito… Writing your own identity provider is rarely a good idea.

## Tokens

| Token | For whom | Contains |
|---|---|---|
| **ID token** | Your app | Who the user is |
| **Access token** | An API | What may be done |
| **Refresh token** | The token endpoint only | |

Never send an ID token to an API as an access token.

**HS256 or RS256/ES256/EdDSA?** HS256: one shared secret; everybody who can check can also create. The others: a private key signs, a public key checks. Choose those when several services check tokens.

## Scopes and permissions

A **scope** limits what the *app* may do (`orders:read`). It doesn't replace the user's own rights. Allowed = scope **and** user permission.

## SSO for companies

- **SAML:** older, XML; still very common in large companies. Use a library, because XML signatures are full of traps.
- **OIDC:** newer, JSON
- **SCIM:** creates and removes accounts automatically when people join or leave

Companies ask for SSO mainly because of the last day of work: one switch closes every door.

## Multi-factor authentication (MFA)

Something you **know** (password), **have** (phone, key), **are** (fingerprint).

| Factor | Strength |
|---|---|
| **Passkey / security key** | Best; can't be used on a fake site |
| Authenticator app (**TOTP**) | Good, but a fake site can still ask for the code |
| Push message | Good with number matching |
| SMS | Weakest, but better than nothing |

Rules for TOTP: show the secret once (QR code), encrypt it in the database, accept one step before and after for wrong clocks, **never accept the same code twice**, limit tries, and give **recovery codes** (stored as hashes).

## Example

[`example.py`](example.py): PKCE and `state` with a pretend provider, and TOTP checked with the official test value.

## Exercise

Create ten recovery codes: shown once, stored only as hashes, each usable once.

Tried it yourself? → [Solution](../../solutions/54_recovery_codes.py)

## Check yourself

1. An attacker steals the `code` from the browser history. Why is it useless?
2. Why must the TOTP secret be encrypted and not hashed?

<details><summary>Answers</summary>

1. It works once, for a short time, and only together with the PKCE verifier.
2. The server needs the original secret to calculate the code.
</details>

**Next:** [55 · Encryption and keys](../55-encryption-and-keys/README.md)
