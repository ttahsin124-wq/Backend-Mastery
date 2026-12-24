# Interview questions

Say your answer **out loud** first, then open it. A good answer has three parts: what it is, why it matters, and one example or disadvantage.

## Junior

<details><summary>What happens when you open a URL?</summary>

DNS finds the IP address, TCP connects, TLS encrypts, and the browser sends an HTTP request. A load balancer or proxy passes it to the app, which checks, queries the database and answers. (Lessons 02, 05)
</details>
<details><summary>PUT, PATCH and POST: what's the difference?</summary>

POST creates or runs an action and isn't idempotent. PUT replaces everything and is idempotent. PATCH changes some fields. (05)
</details>
<details><summary>401 or 403?</summary>

401: not identified. 403: identified, but not allowed. (05)
</details>
<details><summary>How do you store passwords?</summary>

As a slow, salted hash such as Argon2id. Never encrypted, never as plain text, never with simple SHA-256. (22)
</details>
<details><summary>What is SQL injection and how do you prevent it?</summary>

User text becomes part of the SQL command. Use parameters, so that values stay values. (14)
</details>
<details><summary>What does an index do, and what does it cost?</summary>

It finds rows without reading the whole table. It uses disk space and makes writes slower. (16)
</details>
<details><summary>What is dependency injection good for?</summary>

A function receives what it needs, so tests can use fakes and setup lives in one place. (12)
</details>

## Mid

<details><summary>Two users buy the last ticket at the same time. What do you do?</summary>

A conditional update: `SET stock = stock - 1 WHERE id = ? AND stock > 0`, then check the number of changed rows. Alternatives: `SELECT ... FOR UPDATE`, or a version number. A transaction alone isn't enough at the default isolation level. (16)
</details>
<details><summary>An endpoint became slow. What do you do?</summary>

Measure: is it all requests or p99? Since when? Read a trace to find the slow part. Often it's a query: `EXPLAIN ANALYZE`, a missing index, or N+1. Fix one thing and measure again. (25, 35)
</details>
<details><summary>How do you make a payment endpoint safe to retry?</summary>

An idempotency key from the client, stored with a UNIQUE constraint in the same transaction as the payment. The same key returns the saved result. (10)
</details>
<details><summary>How do you keep a cache correct?</summary>

A TTL as a safety net, and delete the key after the database commit. Accept a short time of old data, or don't cache. Mention stampedes. (18)
</details>
<details><summary>Sessions or JWT?</summary>

Sessions can be cancelled at once but need storage. JWTs need no storage but stay valid until they expire, so keep them short and use refresh tokens. (22)
</details>
<details><summary>What does `async` improve, and what not?</summary>

Waiting for many things at once. It doesn't speed up calculation, and one blocking call stops the whole loop. (27)
</details>
<details><summary>A job in the queue ran twice. Is that a bug?</summary>

No. Most queues deliver at least once. Jobs must be idempotent, for example by saving a processed id. (29)
</details>

## Senior

<details><summary>You must save an order and publish an event. What can go wrong?</summary>

A crash between the two. You can't commit to both atomically, so use a transactional outbox with idempotent consumers. (36)
</details>
<details><summary>How do you rename a column with no downtime?</summary>

Expand and contract: add the new one, write to both, copy the old data in batches, read the new one, remove the old one. Each step is its own release. (15)
</details>
<details><summary>When would you split a monolith?</summary>

When teams block each other, or one part needs very different scaling or safety. The price: network failures, harder transactions, more operations. (36)
</details>
<details><summary>One dependency is slow and your whole service dies. Why, and what do you change?</summary>

All workers or connections wait for it. Timeouts, a circuit breaker, a separate limit for it (bulkhead), and a fallback or queue. (28)
</details>
<details><summary>How do you scale a database?</summary>

Queries and indexes, cache, pooling, a bigger machine, replicas (mind the lag), partitioning, and sharding last. (35)
</details>
<details><summary>How do you defend an AI feature against prompt injection?</summary>

Assume it will happen. Give the model only what this user may access, check permission in code, validate the output, and ask a person before actions that can't be undone. (34)
</details>

## Deep dives

<details><summary>Why does PostgreSQL need VACUUM?</summary>

An update writes a new version of the row (MVCC), so readers needn't wait. VACUUM makes the space of old versions usable again. Long open transactions stop it, and the table grows. (47)
</details>
<details><summary>How do you add a cache server without losing the whole cache?</summary>

Consistent hashing with virtual nodes. Only about 1/n of the keys move, instead of almost all with `hash % n`. (52)
</details>
<details><summary>How do you keep the data of many customers apart in one database?</summary>

A `tenant_id` in every table, in the keys and first in the indexes, plus row-level security, so a forgotten `WHERE` isn't a leak. For strong isolation: one database per customer. (48)
</details>
<details><summary>REST, GraphQL or gRPC?</summary>

REST for public and simple APIs. GraphQL for many clients with different needs, with cost limits and DataLoaders. gRPC between your own services. (49, 50)
</details>
<details><summary>How does Kafka keep the order of events?</summary>

Only inside one partition. Use the same key for everything that must stay in order. (51)
</details>
<details><summary>Why store a ledger and not only the balance?</summary>

Every movement stays provable, each transaction sums to zero, and mistakes are found by comparing with the provider. (56)
</details>
<details><summary>What is an error budget good for?</summary>

It turns "how reliable?" into a number, and decides between new features and stability. (58)
</details>
<details><summary>Which design patterns have you really used?</summary>

Name the *problem* first. For example: an adapter for SMS providers, a strategy for payment fees, a state machine for orders. (42)
</details>

## Stories to prepare

- The hardest bug you found, and how
- A decision you would make differently today
- A disagreement and how it ended
- A project from start to finish: problem, decision, result
