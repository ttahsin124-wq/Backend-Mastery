# 55 · Encryption and keys

> **In one minute:** Never invent encryption; use a well-known library and a ready-made recipe. The algorithm is the easy part. The hard part is the **keys**: where they are, who may use them and how you change them.

<details><summary><b>বাংলায় সহজ করে</b></summary>

চারটা আলাদা জিনিস, গুলিয়ে ফেলো না:

- **Encoding (base64):** অন্য অক্ষরে লেখা। কোনো গোপনীয়তা নেই, যে কেউ ফেরাতে পারে।
- **Hash:** একমুখী ছাপ, ফেরানো যায় না। যেমন আঙুলের ছাপ থেকে মানুষ বানানো যায় না।
- **Encryption:** তালা দেওয়া বাক্স, চাবি থাকলে খোলা যায়।
- **Signature:** সিল, যা প্রমাণ করে কে পাঠিয়েছে আর কেউ বদলায়নি।

**Envelope encryption:** প্রতিটি ঘরের আলাদা চাবি, আর সব চাবি একটা শক্ত আলমারিতে। আলমারির চাবিটা থাকে ব্যাংকের ভল্টে (**KMS**)। আলমারির চাবি বদলাতে সব ঘর নতুন করে তালা দিতে হয় না।
</details>

## Four things people mix up

| | Reversible? | Key? | Use |
|---|---|---|---|
| **Encoding** (base64) | By anyone | No | Transport, **not** protection |
| **Hash** (SHA-256, Argon2) | No | No | Passwords, checking files |
| **MAC / signature** (HMAC, Ed25519) | – | Yes | Real sender, nothing changed |
| **Encryption** (AES-GCM) | With the key | Yes | Secrecy |

## Symmetric and asymmetric

- **Symmetric:** the same key locks and opens. Fast. AES-256-GCM, ChaCha20-Poly1305.
- **Asymmetric:** a public and a private key. Slow; used for signatures and for agreeing on a key. Ed25519, X25519, RSA.

TLS uses both: asymmetric to start, symmetric for the data.

## AES-GCM rules

GCM encrypts **and** detects changes (**authenticated encryption**).

1. A **new nonce for every message**. Using one twice with the same key destroys the security. (12 random bytes)
2. The nonce isn't secret; store it beside the ciphertext.
3. Put the context into **associated data (AAD)**, for example `user:42`. Then an encrypted value can't be copied to another user's row.
4. Old modes such as ECB show patterns. Don't use them.

`Fernet` in Python's `cryptography` library is a good ready-made recipe if you need nothing special.

## Where to encrypt

| | Protects against | Doesn't protect against |
|---|---|---|
| **In transit** (TLS) | Listening on the network | A broken server |
| **At rest** (disk) | A stolen disk or backup file | Someone with database access |
| **Field level** (your app) | A database leak | A break-in to the app |
| **End to end** | The server itself | A broken phone |

Encrypted fields can't be searched or sorted. For exact search store an extra **HMAC** of the value (a *blind index*).

## Envelope encryption and KMS

```mermaid
flowchart LR
    K[Master key<br/>never leaves the KMS] -->|encrypts| D[Data keys<br/>one per customer]
    D -->|encrypt| X[Your data]
```

The database stores the *encrypted* data key beside the data. To change the master key, you encrypt only the small data keys again. To destroy one customer's data everywhere, even in backups, destroy their key (**crypto-shredding**).

**KMS/HSM:** AWS KMS, Google Cloud KMS, HashiCorp Vault or OpenBao. Every use is logged.

## Rotation

Give every key an **id** and store it with the data: `v2:nonce:ciphertext`. New data uses the new key, old data can still be read, and a background job re-encrypts. Test the rotation before you need it.

## Common mistakes

- `random` instead of `secrets`
- The key in the same database as the data
- Comparing signatures with `==` instead of `hmac.compare_digest`
- "Encrypted" passwords. Passwords are **hashed**.
- MD5 or SHA-1 for security (inside TOTP, HMAC-SHA-1 is still accepted)

**Post-quantum:** future quantum computers threaten today's RSA and elliptic curves. New standards exist (ML-KEM, ML-DSA), and TLS libraries are adopting them. Keep your libraries up to date, and make algorithms easy to replace.

## Example

[`example.py`](example.py): AES-GCM with AAD, envelope encryption with rotation, a blind index and Ed25519 signatures.

## Exercise

Write a function that re-encrypts all old rows with the newest key, and can be stopped and started again at any time.

Tried it yourself? → [Solution](../../solutions/55_reencrypt.py)

## Check yourself

1. Someone says: "It's safe, we store it as base64."
2. Why encrypt national ID numbers in the app when the disk is already encrypted?

<details><summary>Answers</summary>

1. Base64 is only another way of writing. Anyone can read it.
2. Disk encryption doesn't help when someone can query the database, for example through SQL injection or a leaked password.
</details>

**Next:** [56 · Payments and ledgers](../56-payments-and-ledgers/README.md)
