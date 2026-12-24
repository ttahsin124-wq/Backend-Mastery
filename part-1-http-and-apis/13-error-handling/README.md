# 13 · Error handling and fault tolerance

> **In one minute:** Errors are normal, so plan them. Tell the **client** what they can fix, tell **yourself** (in logs) everything, and never mix the two. When something you depend on fails, fail in a small, controlled way.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Error হবেই, তাই আগে থেকে পরিকল্পনা রাখো। Client কে শুধু সেটুকু বলো যা সে ঠিক করতে পারে; বিস্তারিত রাখো নিজের log এ।

Service নিজের error তোলে (`OutOfStock`), আর এক জায়গায় সেটা HTTP উত্তরে বদলানো হয়।

`except Exception: pass` হলো আগুনের alarm বন্ধ করে ঘুমানো। সমস্যা যায় না, শুধু তুমি জানতে পারো না।
</details>

🎥 Video 16

## Two kinds of errors

| | Expected | Unexpected |
|---|---|---|
| Examples | Not found, out of stock, wrong password | Bug, database down |
| Status | 4xx | 5xx |
| Client sees | A clear, specific message | "Something went wrong" + a request id |
| You do | Usually log at info level | Log the full traceback and alert |

Sending a traceback to a client is a security leak. It shows file paths, library names and sometimes data.

## Global error handling

1. Services raise **your own** exceptions: `OutOfStock`, `NotOwner`.
2. One handler per family turns them into HTTP answers.
3. One last handler catches everything else, logs it and returns a plain 500.

Then controllers need almost no `try/except`. See [`example.py`](example.py).

## Rules for `except`

- Catch the **most specific** exception.
- Catch only where you can **do** something: retry, use a fallback, translate or add information.
- `except Exception: pass` turns a five-minute fix into a five-day hunt.
- Keep the cause: `raise PaymentFailed() from error`.

## Fail early or fail softly?

- **At startup, fail early.** If the database URL is missing, don't start. A broken deployment noticed in ten seconds is much better than one noticed by customers.
- **While running, fail softly.** If the recommendation service is down, show the page without recommendations. This is **graceful degradation**.
- **Security checks fail closed.** If you can't verify permission, the answer is no.

## Tools for unreliable dependencies

Lesson [28](../../part-4-async-and-integrations/28-http-clients-and-resilience/README.md) builds these:

- **Timeout:** never wait forever
- **Retry with backoff and jitter:** for temporary problems only, on idempotent operations only
- **Circuit breaker:** stop calling a service that is clearly down
- **Bulkhead:** limit how much of your capacity one dependency may use
- **Fallback:** older data, a default or a clear message

## Health checks

- **Liveness** (`/health/live`): is the process alive? If not, restart it. Do **not** check the database here, or a database problem will restart all your servers in a loop.
- **Readiness** (`/health/ready`): can it take traffic now? If not, stop sending requests but don't restart.

## Exercise

Add a `NotOwner` exception to `example.py` that returns 403 without changing the final handler. Then write a test that a random `ZeroDivisionError` never leaks its message.

Tried it yourself? → [Solution](../../solutions/13_not_owner.py)

## Check yourself

1. The database is down. What should liveness say, and what should readiness say?
2. Why give the client a request id with a 500?

<details><summary>Answers</summary>

1. Liveness: fine. Readiness: not ready.
2. The user can send it to you, and you find the exact log lines without revealing details.
</details>

**Next:** [Part 2 · 14 · SQL and PostgreSQL](../../part-2-data/14-sql-and-postgresql/README.md)
