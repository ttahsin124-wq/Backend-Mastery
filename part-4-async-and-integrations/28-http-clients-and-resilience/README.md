# 28 · Calling other services: HTTPX and resilience

> **In one minute:** Your backend is also a client: of payment, SMS, maps, AI. Other people's services are slow, break and limit you. Every call needs a **timeout**, some need **retries**, and one dying service must not pull yours down.

<details><summary><b>বাংলায় সহজ করে</b></summary>

অন্যের service ধীর হবে, ভাঙবে, তোমাকে আটকাবে। চারটা সুরক্ষা রাখো:

1. **Timeout:** চিরকাল অপেক্ষা নয়, সবসময় সীমা দাও।
2. **Retry:** শুধু সাময়িক সমস্যায়, প্রতিবার একটু বেশি অপেক্ষা করে।
3. **Circuit breaker:** ফিউজের মতো। বারবার ব্যর্থ হলে কিছুক্ষণ চেষ্টাই বন্ধ।
4. **Fallback:** বিকল্প উত্তর।

Payment এর timeout হলে সাবধান: টাকা হয়তো কাটা হয়ে গেছে। Idempotency key ছাড়া আবার পাঠাবে না।
</details>

🎥 Video 16

## HTTPX and HTTPX2

**HTTPX** is a modern HTTP client for Python with both normal and async versions. In 2026 the Pydantic team published **HTTPX2**, a continuation with the same API. FastAPI's own guidance and test client now prefer it, so this course uses `httpx2`.

```python
import httpx2                 # older projects:  import httpx
```

Everything you learn works in both. In an old project you'll simply see `httpx` in place of `httpx2`. Don't mix them in one project: an `httpx2` error isn't caught by `except httpx.HTTPError`.

## Use one client, not one per call

```python
async with httpx2.AsyncClient(
    base_url="https://api.example.com",
    timeout=httpx2.Timeout(5.0, connect=2.0),
) as client:
    response = await client.get("/users/42")
    response.raise_for_status()      # 4xx and 5xx become exceptions
```

A client keeps connections open and reuses them, which saves DNS, TCP and TLS each time. In FastAPI create it with `scope="lifespan"` (lesson 26).

## The four protections

**1. Timeout: always.** Without one, a stuck service holds your requests until you have no capacity left.

**2. Retry: carefully.**
- Only for problems that may pass: connection errors, 429, 502, 503, 504. Never for 400 or 401.
- Only when repeating is safe (GET), or with an idempotency key.
- **Exponential backoff:** wait 0.5, 1, 2, 4 seconds…
- **Jitter:** add randomness, or a thousand clients will return at the same instant.
- Respect `Retry-After`, and stop after a few tries.
- Retry at **one** level only. Three layers with three tries each make 27 calls.

**3. Circuit breaker.**

```mermaid
stateDiagram-v2
    Closed --> Open: too many failures
    Open --> HalfOpen: after a pause
    HalfOpen --> Closed: a test call works
    HalfOpen --> Open: it fails
```

Closed = normal. Open = don't even try, fail immediately. This protects you *and* gives the other side time to recover.

**4. Fallback.** Old cached data, a simpler answer, or "we'll send it later" with a queue.

## Deadlines

If your user waits at most 5 seconds, three calls of 5 seconds each can't fit. Think about the **total** time and give each step its share.

## Example

[`example.py`](example.py): a retry with backoff and a circuit breaker, tested against a fake unreliable server using `MockTransport`, so nothing leaves your computer. In real projects, the `tenacity` library does the retry part for you.

## Exercise

Support the `Retry-After` header in the retry function.

Tried it yourself? → [Solution](../../solutions/28_retry_after.py)

## Check yourself

1. `POST /payments` times out. May you retry?
2. Why add jitter?

<details><summary>Answers</summary>

1. Only with an idempotency key, because the payment may already have happened.
2. Otherwise all clients retry together and knock the recovering service over again.
</details>

**Next:** [29 · Background jobs](../29-background-jobs/README.md)
