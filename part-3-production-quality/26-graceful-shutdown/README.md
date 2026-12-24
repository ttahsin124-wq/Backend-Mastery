# 26 · Graceful shutdown

> **In one minute:** Your server is stopped many times, at every deployment. **Graceful shutdown** means: accept no new work, finish what has started, close connections, then exit. Without it, every deployment breaks some users' requests.

<details><summary><b>বাংলায় সহজ করে</b></summary>

দোকান বন্ধ করার মতো: আগে নতুন customer ঢোকা বন্ধ, ভেতরে যারা আছে তাদের কাজ শেষ, তারপর আলো নিভিয়ে তালা।

**SIGTERM** মানে ভদ্রভাবে "এবার থামো", তুমি গুছিয়ে নিতে পারো। **SIGKILL** মানে সাথে সাথে শেষ, কোনো সুযোগ নেই।

যেভাবে খুলেছ তার **উল্টো ক্রমে** বন্ধ করো। Database আগে বন্ধ করলে চলমান request গুলো ব্যর্থ হবে।
</details>

🎥 Video 19

## Signals

| Signal | From | Can you react? |
|---|---|---|
| `SIGTERM` | Docker, Kubernetes, systemd, `kill` | ✅ "please stop" |
| `SIGINT` | Ctrl+C | ✅ |
| `SIGKILL` | `kill -9`, or when patience ends | ❌ immediate death |

Docker waits 10 seconds after SIGTERM, Kubernetes 30 by default, then SIGKILL.

## The right order

```mermaid
flowchart LR
    A[SIGTERM] --> B[Readiness says: not ready]
    B --> C[Stop accepting connections]
    C --> D[Finish running requests<br/>with a time limit]
    D --> E[Close database pool,<br/>Redis, HTTP clients]
    E --> F[Send last logs] --> G[Exit]
```

Close things in the **reverse** order of opening. If the database closes first, the requests still running will fail.

## In FastAPI

Uvicorn already handles SIGTERM: it stops accepting and waits for running requests. You add the cleanup of your own resources with a **lifespan dependency**:

```python
async def get_http_client():
    async with httpx2.AsyncClient() as client:   # opened once, at startup
        yield client                             # closed once, at shutdown

ClientDep = Annotated[httpx2.AsyncClient, Depends(get_http_client, scope="lifespan")]
```

Older code uses `FastAPI(lifespan=...)` for the same purpose, which still works. `@app.on_event("startup")` is deprecated.

Set a limit so a stuck request can't block forever:
`uvicorn app:app --timeout-graceful-shutdown 20`, shorter than the platform's own limit.

## Two traps

**The shell trap.** In a Dockerfile, `CMD uvicorn app:app` starts a shell that may not pass SIGTERM on, so your app never hears it. Use the list form: `CMD ["fastapi", "run", "app/main.py"]`.

**The Kubernetes gap.** When a pod stops, traffic can still arrive for a moment, because the news needs time to spread. A short `preStop` sleep of a few seconds closes the gap.

## Background workers

A worker should stop taking new jobs and finish the current one, or put it back in the queue. This is safe only if jobs are **idempotent** (lesson 29).

You can still be killed at any moment: power failure, out of memory. So graceful shutdown is politeness, while **transactions and idempotency are the real safety**.

## Example

[`example.py`](example.py) starts a real server, sends a slow request, sends SIGTERM in the middle, and shows that the request still succeeds. (It uses Unix signals; on Windows, use WSL.)

## Exercise

Change the slow request to 5 seconds and set the graceful limit to 1. What does the client see?

Tried it yourself? → [Solution](../../solutions/README.md#lesson-26)

## Check yourself

1. Why close the database pool last?
2. The logs show that every deployment ends with SIGKILL. Two possible causes?

<details><summary>Answers</summary>

1. Requests that are still finishing need it.
2. The process never receives SIGTERM (the shell form of CMD), or some request or connection lasts longer than the allowed time.
</details>

**Next:** [Part 4 · 27 · Concurrency](../../part-4-async-and-integrations/27-concurrency-and-parallelism/README.md)
