# Solutions

**Try for at least 30 minutes before you look.** Being stuck is where the learning happens. Your answer may be different and still be right.

After reading a solution, close it and write it yourself.

**বাংলায়:** আগে অন্তত ৩০ মিনিট নিজে চেষ্টা করো, তারপর দেখো। দেখার পর ফাইল বন্ধ করে আবার নিজে লেখো। তোমার উত্তর আলাদা হলেও ঠিক হতে পারে।

## Solutions in code

Run one with `python solutions/14_sql_queries.py`, or all with `python scripts/run_examples.py`.

| Lesson | Exercise |
|---|---|
| 03 | [Retry decorator](03_retry_decorator.py) |
| 06 | [PATCH a task](06_patch_task.py) |
| 08 | [Product models with a Decimal price](08_product_models.py) |
| 09 | [Register model](09_register_model.py) |
| 12 | [Split into three layers](12_three_layers.py) |
| 13 | [NotOwner error](13_not_owner.py) |
| 14 | [Three SQL queries](14_sql_queries.py) |
| 15 | [Users with addresses](15_addresses.py) |
| 16 | [Optimistic locking](16_optimistic_locking.py) |
| 18 | [Cached top products](18_top_products.py) |
| 19 | [Title counts three times](19_title_boost.py) |
| 20 | [Signed maximum size](20_signed_max_size.py) |
| 21 | [List from the environment](21_allowed_origins.py) |
| 22 | [Refresh tokens](22_refresh_tokens.py) |
| 25 | [Order counter and slow requests](25_slow_requests.py) |
| 27 | [Limited downloads](27_limited_downloads.py) |
| 28 | [Retry-After](28_retry_after.py) |
| 29 | [Waiting longer each time](29_run_after.py) |
| 30 | [Send a webhook](30_send_webhook.py) |
| 31 | [Joined and left](31_joined_left.py) |
| 32 | [Twilio adapter](32_twilio_sms.py) |
| 33 | [QR code](33_qr_code.py) |
| 34 | [Small eval](34_small_eval.py) |
| 36 | [Trip saga](36_trip_saga.py) |
| 42 | [New payment method](42_new_payment_method.py) |
| 43 | [Overdue rule](43_overdue_rule.py) |
| 44 | [Sliding-window limiter](44_sliding_window.py) |
| 47 | [Log compaction](47_log_compaction.py) |
| 48 | [School schema](48_school_schema.py) |
| 49 | [GraphQL reviews](49_graphql_reviews.py) |
| 50 | [gRPC Reserve](50_grpc_reserve.py) |
| 51 | [Snapshots](51_snapshots.py) |
| 52 | [Weighted hash ring](52_weighted_ring.py) |
| 53 | [Count-min sketch](53_count_min_sketch.py) |
| 54 | [Recovery codes](54_recovery_codes.py) |
| 55 | [Re-encrypt all rows](55_reencrypt.py) |
| 56 | [Refunds](56_refunds.py) |
| 57 | [Slugify properties](57_slugify_properties.py) |
| 60 | [Agent budget](60_agent_budget.py) |
| 61 | [Resume an import](61_resume_import.py) |

Lessons 07 and 17 have the answer inside the lesson. Lessons 00 and 41 have nothing to solve. The [final project's exercises](../capstone/README.md#exercises) have no solutions on purpose: they are your real test.

## Written answers

### Lesson 01

For example: `GET https://example.com/style.css` → `200`, `Content-Type: text/css`. Look for one request that returns JSON; that is the backend's data. Try to find a `POST` too, for example when you log in or search.

### Lesson 02

In `curl -v https://example.com`:

| You see | Step |
|---|---|
| `Host example.com was resolved` / `IPv4: ...` | DNS |
| `Trying ...:443`, `Connected to ...` | TCP |
| `TLS handshake`, `SSL connection using TLSv1.3`, certificate details | TLS |
| `> GET / HTTP/...` | your request (`>` = sent) |
| `< HTTP/... 200` | the response (`<` = received) |

The exact words depend on your version of curl.

### Lesson 04

```bash
git init conflict && cd conflict
echo "price = 10" > shop.txt && git add . && git commit -m "Start"
git switch -c other   && echo "price = 20" > shop.txt && git commit -am "Price 20"
git switch -          && echo "price = 30" > shop.txt && git commit -am "Price 30"
git merge other       # CONFLICT
```

The file now contains both versions:

```
<<<<<<< HEAD
price = 30
=======
price = 20
>>>>>>> other
```

Keep what is right, delete the three marker lines, then `git add shop.txt` and `git commit`. To give up instead: `git merge --abort`.

### Lesson 05

```bash
curl -i https://example.com                 # 200
curl -i http://github.com                   # 301, with a Location header to https
curl -i https://example.com/does-not-exist  # 404
```

Websites change, so you may get another code. Explain what you really see: `Content-Type`, `Cache-Control`, and `Location` for the 301.

### Lesson 10

| Endpoint | Success | Two failures |
|---|---|---|
| `GET /restaurants?area=dhanmondi` | 200 | 422 bad filter, 429 too many requests |
| `GET /restaurants/{id}/menu` | 200 | 404, 503 |
| `POST /orders` (+ Idempotency-Key) | 201 | 409 restaurant closed, 422 quantity 0 |
| `GET /orders/{id}` | 200 | 401, 404 (also for a stranger's order) |
| `POST /orders/{id}/cancel` | 200 | 404, 409 already on the way |
| `POST /orders/{id}/payments` (+ key) | 202 | 409 already paid, 422 |
| `PATCH /deliveries/{id}` (driver) | 200 | 403 not a driver, 409 wrong status |
| `POST /orders/{id}/reviews` | 201 | 409 already reviewed, 422 rating 9 |

Check yours: nouns in the URL, an idempotency key where money moves, and `409` when the request is fine but the *situation* doesn't allow it.

### Lesson 11

```python
@app.get(
    "/tasks/{task_id}",
    tags=["tasks"],
    summary="Read one task",
    responses={404: {"model": Problem, "description": "There is no task with this id"}},
)
def read_task(task_id: Annotated[int, Path(examples=[1])]) -> Task:
    """Returns the task, whether it is done or not."""
```

`Problem` is a small model with `detail: str`. In `/docs` the 404 now appears with its shape.

### Lesson 23

There is no single answer, but these are the things people most often find in their own first API: no check of the owner; no limit on `page_size`; no `extra="forbid"`; a secret in the code; no rate limit on login. Fix the owner check first.

### Lesson 24

Yes, one fails: `test_delivery_is_free_from_1000_taka[100000-0]`, the test exactly **on** the border. The other six still pass. Without that one line, the bug would have reached your customers.

### Lesson 26

The client gets an error, not `{"done": true}`: the server cancels the request after 1 second. In our test with Uvicorn 0.58 the client received status **500**, and the pool was still closed properly afterwards. So the limit must be longer than your slowest normal request, and slower work belongs in a background job.

### Lesson 35

```bash
fastapi run example.py --workers 1       # then again with --workers 4
oha -z 20s -c 50 http://127.0.0.1:8000/tasks
```

This API only reads a dictionary, so the **CPU** reaches its limit first. More workers help until you've used all CPU cores (and `oha` needs some of them too). With a real database, the database or the connection pool is usually first.

Did you notice? With 4 workers, a task that you create sometimes "disappears", because every worker has its own dictionary (lesson 06).

### Lesson 37

An example for a typical student project:

| Factor | Mark | Why |
|---|---|---|
| 2 Dependencies | ⚠️ | `requirements.txt` has no versions |
| 3 Config | ❌ | the password is in the code |
| 6 Processes | ❌ | uploads are on the local disk |
| 10 Parity | ⚠️ | SQLite here, PostgreSQL there |

Config (3) is the worst: a leaked password is an emergency, the others are not.

### Lesson 38

After changing a file in `app/`, these steps are reused (`CACHED`): the base image, `COPY requirements.txt`, `pip install`, and the copies of `alembic.ini` and `migrations`. `COPY app` and everything after it runs again. Now change `requirements.txt` and compare: `pip install` runs again too.

### Lesson 39

You're finished when all of this is true: the address starts with `https://`; `/docs` opens on your phone without Wi-Fi; the app listens on `0.0.0.0` and on the port the platform gives you (often in the variable `PORT`); a new `git push` changes the live version.

If it doesn't start, read the platform's log from the last line upwards. The usual reasons are a missing environment variable or the wrong port.

### Lesson 40

**Train tickets, one page:**

- **Numbers:** 100,000 people, 500 seats, everybody within a minute. That's about 1,700 people per second, and many click repeatedly, so plan for maybe 10,000 requests per second. Only 500 of them can win.
- **Main idea:** keep most people away from the database.
- **Waiting room:** at 8:00 everyone gets a place in a queue (Redis). We let in small groups. A random order is fairer than rewarding the fastest internet.
- **Hold a seat:** `UPDATE seats SET status='held', user_id=:u, held_until=now() + interval '10 minutes' WHERE id=:s AND (status='free' OR (status='held' AND held_until < now()))`. One row changed = you have it. An expired hold becomes free by itself.
- **Pay:** with an idempotency key. If the payment arrives after the hold has expired and the seat is gone, refund automatically.
- **Failures:** Redis is down → show "please wait", don't open the gate. Payment is slow → the hold continues, and a job checks the result.
- **Abuse:** a limit per account and per identity document, and a check for bots.

**ADR: Seats are held in PostgreSQL, not in Redis**

- *Situation:* a seat must never be sold twice.
- *Options:* a lock in Redis (faster), or a conditional UPDATE in PostgreSQL.
- *Decision:* PostgreSQL. The seat and the order are in the same transaction, and a restart loses nothing.
- *Price:* fewer attempts per second, which is why we need the waiting room.

### Lesson 45

1. **Notice:** the memory graph rises in a straight line and falls only at a restart. (Rising and then flat is normal.)
2. **Limit the damage:** restart regularly (`--limit-max-requests` in Uvicorn), and set a memory limit. This is first aid, not the cure.
3. **Narrow it down:** since which release? Does it grow with the requests, or also at night? With one endpoint?
4. **Find it:** take a `tracemalloc` snapshot, send 1,000 requests, take another and compare. For a running process, `memray` or `py-spy` help.
5. **Usual suspects:** a global `dict` or list; `@lru_cache(maxsize=None)`; clients or sessions that are never closed; tasks that never end; a growing queue.
6. **Prove it:** a test that sends 5,000 requests and checks that memory stays flat. Then watch the graph for some days.

### Lesson 46

The app's log is empty, so the request never reached your code, or the connection broke around it.

| Suspect | How to check |
|---|---|
| **The app closes idle connections earlier than the proxy** (most likely) | Compare the timeouts. Uvicorn's `--timeout-keep-alive` is 5 seconds by default; make it longer than the proxy's |
| Deployments: a stopped server still gets requests | Do the 502s happen at release times? → lesson 26 |
| A worker is killed (memory) | `dmesg`, exit code 137, restarts |
| Too many connections waiting | `ss -s`, `--backlog`, CPU load |

Read the *proxy's* error log first. "connection reset by peer" or "upstream prematurely closed" points to the first one.

### Lesson 58

**Orders were impossible for 12 minutes (12:00–12:12)**

*Summary:* a migration created an index on `orders` and blocked all writes to the table.

*Effect:* about 340 customers couldn't order. No data was lost. (Always give numbers.)

*Timeline:* 12:00 deployment starts · 12:01 error rate 40% · 12:04 alert · 12:07 cause suspected in `pg_stat_activity` · 12:10 migration cancelled · 12:12 normal.

*Why was it possible?*
1. `CREATE INDEX` without `CONCURRENTLY` blocks writes.
2. The review didn't notice: the test database has 1,000 rows, so it took no time there.
3. Migrations had no `lock_timeout`, and could run at noon.

*Went well:* the alert came by itself, and the cause was found quickly.

| Action | Who | Until |
|---|---|---|
| A linter for dangerous migrations in CI (for example Squawk) | Nadia | Friday |
| Set `lock_timeout = '5s'` for migrations | Karim | tomorrow |
| Test database with a realistic size | Rahim | end of month |

No sentence says "Rahim made a mistake".

### Lesson 59

After `kubectl delete pod`, a new pod with a new name appears within seconds: the Deployment wants three. With a wrong image name, `kubectl get pods` shows `ErrImagePull` or `ImagePullBackOff`, `describe` shows the reason under *Events*, and **the old pods keep working**, because of `maxUnavailable: 0`. `kubectl rollout undo deployment/api` brings back the old version.

With `kind`, don't forget `kind load docker-image <name>`, or the cluster looks for your image on the internet.

### Lesson 62

An example ADR:

> **ADR 3: PostgreSQL as the only database** (accepted, 2026-12-24)
> **Situation:** we need orders, users and a simple search. Two developers, about 5,000 orders per month.
> **Options:** PostgreSQL · MongoDB · PostgreSQL + Elasticsearch
> **Decision:** only PostgreSQL. Its full-text search is enough for 10,000 products.
> **Consequences:** one system to back up and understand. No typo tolerance. We look at this again above 500,000 products or when customers complain about the search.

In your review, did you find anything? Most people find at least one unclear name and one missing error case in their own code after a day.

### Lesson 63

Typical answers for **Django**: easier are the admin panel, login, forms, migrations and one obvious way for everything. Harder are async, automatic API docs (you need an extra package), the number of files at the start, types, and leaving the ORM.

For **Go**: easier are deployment (one file), concurrency, speed, start-up time and reading other people's code. Harder are validation, repeated `if err != nil`, no automatic docs, writing SQL mapping yourself and more lines in general.

### Lesson 64

**Load:** 50,000 orders a day, mostly in 4 hours → about 3.5 orders per second, perhaps 15 at the peak. Browsing is perhaps 100 times more: 350–1,500 reads per second. Riders: 2,000 × one position every 5 seconds = 400 small writes per second.

**You need:**
- One modular monolith, **one** PostgreSQL, Redis, object storage + CDN for photos
- Menus in the cache (they change rarely)
- An order **state machine** with conditional updates; idempotency keys for payments; outbox + worker for notifications
- Rider positions in Redis geo, not in PostgreSQL
- SSE or polling every 10 seconds for "where's my food?"
- An offer to one rider with a time limit

**You don't need:** Kafka, sharding, microservices, Kubernetes, a separate search engine. Write down *when* you would (for example ten cities).

**Failures:** maps are down → show the address without a time. Payment is slow → the order waits as "pending". A restaurant doesn't answer in 5 minutes → call, then cancel and refund.
