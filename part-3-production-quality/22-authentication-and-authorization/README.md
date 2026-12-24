# 22 · Authentication and authorization

> **In one minute:** **Authentication** asks "who are you?". **Authorization** asks "are you allowed to do this?". The first happens once per request. The second must happen for **every object** you touch, and forgetting it is the most common serious API bug.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Authentication:** তুমি কে? (ID card দেখানো)। **Authorization:** এই ঘরে ঢোকার অনুমতি আছে? দুটো আলাদা প্রশ্ন।

Password কখনো সরাসরি রাখবে না, **Argon2 hash** রাখবে। Hash হলো মাংস কিমা করার মতো: কিমা থেকে আর আস্ত মাংসে ফেরা যায় না।

**JWT** একটা খোলা চিঠি যাতে সিল মারা আছে: সবাই পড়তে পারে, কিন্তু বদলালে ধরা পড়ে। তাই ভেতরে গোপন কিছু রাখবে না।

সবচেয়ে সাধারণ ভুল: `/invoices/7` কে `/invoices/8` করলে অন্যের invoice দেখা যাওয়া। **প্রতিটি জিনিসে** মালিক কে তা দেখো।
</details>

🎥 Video 8

## Storing passwords

Never store a password. Store a **slow, salted hash**.

- **Hash:** easy forwards, practically impossible backwards. This is different from encryption, which can be reversed with a key.
- **Salt:** random data added to each password, so equal passwords get different hashes.
- **Slow on purpose:** normal hashes like SHA-256 let an attacker try billions of guesses per second. Use **Argon2id** (or bcrypt, scrypt).

```python
from pwdlib import PasswordHash
hasher = PasswordHash.recommended()     # Argon2
hasher.hash(password) ; hasher.verify(password, saved_hash)
```

## Sessions or tokens?

| | Session | JWT access token |
|---|---|---|
| Client holds | A random id | A signed card with data |
| Server holds | The session, in Redis or the database | Nothing |
| Log out now | Easy: delete it | Hard: the token stays valid until it expires |
| Good for | Websites, one backend | Mobile apps, many services |

Sessions are a very good choice for a normal website. JWT is not "more modern", it's a different trade.

## What a JWT is

`header.payload.signature`: three base64 parts. **Anyone can read the payload.** The signature only proves that nobody changed it. Never put secrets inside.

```json
{"sub": "42", "exp": 1790000000, "iss": "shop-api", "aud": "shop-app"}
```

Rules: short life (5–15 minutes) · always say which algorithm you accept when verifying · check `exp`, and `iss` and `aud` when you use them.

**Refresh tokens** last longer and are used only to get new access tokens. Save their hash in the database, replace them on every use, and if an old one is used again, treat it as stolen and cancel the whole family.

**Where does a browser keep it?** In a cookie with `HttpOnly` (JavaScript can't read it), `Secure` (HTTPS only) and `SameSite=Lax`. `localStorage` can be read by any script injected into your page.

## OAuth 2 and "Log in with Google"

- **OAuth 2** gives an app limited access without sharing a password.
- **OpenID Connect** adds identity on top: *who* the person is.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Your app
    participant G as Google
    A->>G: send the user to log in (state, PKCE challenge)
    U->>G: logs in and agrees
    G-->>A: one-time code
    A->>G: code + PKCE verifier
    G-->>A: tokens
```

Use the **authorization code flow with PKCE**, through a well-tested library. **Passkeys** (WebAuthn) replace passwords with a key kept on the device and resist fake login pages.

**API keys** identify a *program*, not a person. Show one once, store only its hash, and let the owner cancel it.

## Authorization

| Model | Rule | Example |
|---|---|---|
| **RBAC** | By role | admins can delete posts |
| **ABAC** | By attributes | managers can approve under 50,000 in their own department |
| **ReBAC** | By relationship | editors of a folder can edit its files |

Start with roles **plus ownership checks**.

```python
# ❌ any logged-in user can read any invoice by changing the number
invoice = get_invoice(invoice_id)

# ✅ the owner is part of the question
invoice = get_invoice(invoice_id, owner_id=user.id)   # not found → 404
```

This bug is called **BOLA** (or IDOR), and it is number one on OWASP's API list. Answering 404 instead of 403 also hides whether the invoice exists.

## Common mistakes

- "Email not found" / "wrong password" as separate messages. That tells attackers who has an account. Use one message, and take equally long in both cases.
- No rate limit on login
- Password-reset links that last for days or work twice
- Inventing your own encryption

## Example

[`example.py`](example.py): register, log in, an expired token, a forged token, roles and the ownership check. In real code, read the secret from settings.

## Exercise

Add refresh tokens with rotation: each can be used once, and using an old one cancels them all.

Tried it yourself? → [Solution](../../solutions/22_refresh_tokens.py)

## Check yourself

1. A colleague puts the user's phone number in a JWT "because it's encrypted". What do you say?
2. A user changes `/invoices/7` to `/invoices/8` and sees a stranger's invoice. Which check is missing?

<details><summary>Answers</summary>

1. It's signed, not encrypted. Anyone holding the token can read it.
2. Authorization for that object. Authentication worked fine.
</details>

**Next:** [23 · Security](../23-security/README.md)
