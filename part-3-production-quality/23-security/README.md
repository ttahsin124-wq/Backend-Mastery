# 23 · Security

> **In one minute:** Assume every input is hostile, every key can leak and every dependency can have a hole. Use several layers, so that one mistake isn't a disaster.

<details><summary><b>বাংলায় সহজ করে</b></summary>

ধরে নাও সব input শত্রুর, সব key একদিন ফাঁস হতে পারে। তাই কয়েক স্তরের সুরক্ষা রাখো, যেন এক ভুলে সব না যায়।

**Injection** এর মূল কথা: data যেন command হয়ে না যায়। **SSRF:** তোমার server কে দিয়ে ভেতরের গোপন ঠিকানা খোলানো। **Rate limit:** একজন যেন মিনিটে হাজার বার চেষ্টা না করতে পারে।

যার যতটুকু দরকার, শুধু ততটুকু অনুমতি দাও। এই পরীক্ষাগুলো শুধু নিজের system এ করবে।
</details>

🎥 Video 20

## OWASP Top 10 (2025) in plain words

| | Risk | Your main defence |
|---|---|---|
| A01 | Broken access control | Check permission for every object; deny by default |
| A02 | Security misconfiguration | Same safe setup everywhere; no debug mode or default passwords |
| A03 | Software supply chain failures | Lock versions, scan dependencies, protect your build system |
| A04 | Cryptographic failures | HTTPS, strong password hashing, no home-made crypto |
| A05 | Injection | Parameters, never text glued into a command |
| A06 | Insecure design | Think about abuse *before* coding |
| A07 | Authentication failures | MFA, rate limits, safe sessions |
| A08 | Software or data integrity failures | Verify signatures of updates and incoming data |
| A09 | Logging and alerting failures | Record security events and alert on them |
| A10 | Mishandling of exceptional conditions | Fail closed; no half-finished state |

Read the original: [owasp.org/Top10/2025](https://owasp.org/Top10/2025/). For APIs there's also the [API Security Top 10](https://owasp.org/www-project-api-security/), which starts with broken object-level authorization (lesson 22).

## The attacks, and how they fail

**Injection.** User text becomes part of a command: SQL, shell, HTML. The cure is always to keep data separate from commands.
```python
subprocess.run(["convert", filename])                 # ✅ a list; no shell
subprocess.run(f"convert {filename}", shell=True)     # ❌ filename = "x; rm -rf /"
```

**XSS.** An attacker's script runs in your user's browser. Escape output, and send a `Content-Security-Policy` header.

**CSRF.** Another site makes the user's browser send a request with the user's cookies. Use `SameSite` cookies, plus a CSRF token for important forms. An API that takes the token from the `Authorization` header is not exposed, because browsers don't add that by themselves.

**SSRF.** Your server is tricked into fetching an internal address: "Import image from URL" with `http://169.254.169.254/` (cloud credentials!). Allow only known hosts, or block private addresses after resolving the name, and don't follow redirects blindly.

**Path traversal.** `../../etc/passwd`. Never build paths from user input; resolve the path and check that it stays inside your folder.

**Mass assignment.** `{"is_admin": true}`. Use separate input models with `extra="forbid"`.

**Brute force and overload.** Rate limits, body size limits, timeouts and maximum page sizes.

## Security headers

`Strict-Transport-Security` · `Content-Security-Policy` · `X-Content-Type-Options: nosniff` · `Referrer-Policy`

## Rate limiting

| Algorithm | Idea |
|---|---|
| Fixed window | 100 per minute; allows a double burst at the edge of two windows |
| Sliding window | Smoother, a little more memory |
| **Token bucket** | Tokens refill steadily; allows short bursts. Very common |

Limit by user *and* by IP address, answer `429` with `Retry-After`, and be stricter on login, password reset and SMS sending, because every SMS costs you money. With several servers, keep the counters in Redis.

## Dependencies

```bash
pip install pip-audit && pip-audit     # known holes in your packages
```

Turn on Dependabot in GitHub. Before installing a package, check the spelling: attackers publish look-alike names.

## Least privilege

The app's database user shouldn't be able to drop tables. The server shouldn't run as root. The API key for sending email shouldn't be able to delete accounts.

## Checklist before release

- [ ] Every endpoint: who may call it? Every object: who owns it?
- [ ] No secrets in Git, logs or error messages
- [ ] HTTPS everywhere, including redirects
- [ ] Limits on body, page size, upload, login attempts
- [ ] Dependencies scanned
- [ ] Backups exist **and you have restored one**
- [ ] You know what to do when a key leaks

## Example

[`example.py`](example.py): safe file paths, an SSRF guard and a token bucket. Test only systems you own or have permission to test. To practise attacks legally, use OWASP Juice Shop or PortSwigger's Web Security Academy.

## Exercise

Use the checklist on your own API from earlier lessons and fix what you find.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-23)

## Check yourself

1. Why isn't CORS a protection against `curl`?
2. What do SQL injection, XSS and shell injection have in common?

<details><summary>Answers</summary>

1. Only browsers obey CORS.
2. Data from outside is treated as code.
</details>

**Next:** [24 · Testing](../24-testing/README.md)
