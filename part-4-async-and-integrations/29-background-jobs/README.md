# 29 · Background jobs and task queues

> **In one minute:** Don't make the user wait for slow work. Save a "job" in a queue, answer immediately with `202 Accepted`, and let a separate **worker** do it. Jobs can run twice, so make them **idempotent**.

<details><summary><b>বাংলায় সহজ করে</b></summary>

User কে দাঁড় করিয়ে রেখে ধীর কাজ করবে না। Laundry তে কাপড় দিলে যেমন একটা রসিদ পাও, তেমনি সাথে সাথে `202 Accepted` দাও, আর আলাদা **worker** পরে কাজটা করুক।

একটা job **দুবার চলতে পারে**: worker কাজ শেষ করল, কিন্তু "শেষ" লেখার আগেই বন্ধ হয়ে গেল। তাই job এমন বানাও যেন দুবার চললেও SMS একবারই যায়।

বারবার ব্যর্থ job আলাদা জায়গায় (**dead-letter queue**) রাখো, যেন কেউ দেখতে পারে।
</details>

🎥 Video 14

```mermaid
flowchart LR
    U[User] -->|POST /reports| A[API]
    A -->|202 + job id| U
    A -->|put job| Q[(Queue)]
    Q --> W1[Worker 1]
    Q --> W2[Worker 2]
    W1 --> D[(Result)]
    U -.->|GET /jobs/7| A
```

**Good for a queue:** email, SMS, PDFs, video, AI calls, reports, syncing with other systems.

## Which tool?

| Tool | When |
|---|---|
| FastAPI `BackgroundTasks` | Tiny work that may be **lost** if the server restarts |
| **Celery** | The classic Python choice: many features, more setup |
| Dramatiq, RQ, Taskiq | Smaller alternatives (ARQ also appears in older tutorials, but it is in maintenance-only mode) |
| A PostgreSQL table | Surprisingly good at moderate scale, no new server |
| Temporal | Long processes with many steps |

Brokers (the queue itself): Redis, RabbitMQ, Amazon SQS.

## Delivery promises

- **At most once:** may be lost, never repeated
- **At least once:** never lost, may be **repeated** ← almost every queue
- **Exactly once:** not possible for the delivery itself. You get the *effect* with at-least-once + idempotent jobs.

Why repeated? The worker finishes the work and dies before it can say "done". The queue gives the job to another worker.

## Rules for good jobs

1. **Idempotent:** "send receipt for order 981" first checks whether the receipt was sent.
2. **Small message:** send the id, not the whole object. The worker reads the fresh data.
3. **Retry with backoff**, and a limit.
4. **Dead-letter queue:** jobs that keep failing go to a separate place, where a human looks. Set an alert on it.
5. **Timeout** for each job.
6. **Put the job in the queue after the database commit.** Otherwise the worker may look for a row that isn't there yet.

Point 6 has a hole: a crash between commit and queue loses the job. The **outbox pattern** (lesson 36) closes it.

## Scheduled jobs

"Every night at 2:00" is a **cron** job. With three servers it would run three times, so use one scheduler or a lock. Say which timezone you mean.

```
┌ minute  ┌ hour  ┌ day  ┌ month  ┌ weekday
0         2       *      *        *          → every day at 02:00
```

## What to watch

Queue length, age of the oldest job, failure rate, dead-letter count. A growing age means you need more workers.

## Celery in a few lines

```python
app = Celery("shop", broker="redis://localhost:6379/0")

@app.task(bind=True, max_retries=5, acks_late=True)
def send_receipt(self, order_id: int):
    try: ...
    except TemporaryError as error:
        raise self.retry(exc=error, countdown=2 ** self.request.retries)
```
Start it with `celery -A tasks worker`, and call `send_receipt.delay(981)`.

## Example

[`example.py`](example.py) builds a queue inside a database table, with retries, dead letters and idempotency. That way you see what Celery does for you.

In PostgreSQL, workers take jobs safely with `SELECT ... FOR UPDATE SKIP LOCKED`.

## Exercise

Add a `run_after` time so that retries wait longer each time.

Tried it yourself? → [Solution](../../solutions/29_run_after.py)

## Check yourself

1. A worker crashes after sending an SMS but before marking the job done. What happens, and how do you prevent two SMS?
2. When is `BackgroundTasks` acceptable?

<details><summary>Answers</summary>

1. The job runs again. Save a "sent" record under a unique key and check it first; if the provider supports idempotency keys, use one too.
2. When losing the work is no problem, such as warming a cache.
</details>

**Next:** [30 · Webhooks](../30-webhooks/README.md)
