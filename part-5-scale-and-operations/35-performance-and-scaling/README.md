# 35 · Performance and scaling

> **In one minute:** Measure first, then fix the **slowest** thing, then measure again. Most slow backends need a better query, an index or a cache, not more servers.

🎥 Videos 21–22

## The words

- **Latency:** time for one request. **Throughput:** requests per second.
- **p50 / p95 / p99:** the time within which 50, 95 or 99% of requests finish. If a page makes 20 calls, the slow 1% reaches many users.
- **Bottleneck:** the one part that limits everything. Improving anything else changes nothing.

**Little's Law:** requests in progress = requests per second × seconds each. With 100 requests/second taking 0.5 s, 50 are always in progress, so you need capacity for 50.

## The order to work in

1. **Measure:** where does the time go? Use traces, `EXPLAIN ANALYZE`, a profiler (`py-spy`).
2. **Do less:** remove N+1 queries, add an index, select fewer columns, paginate.
3. **Do it once:** cache.
4. **Do it later:** queue.
5. **Do it together:** batch inserts, parallel calls.
6. **Do it elsewhere:** CDN, more servers.

Rough numbers worth remembering (they vary by machine):

| Operation | Around |
|---|---|
| Memory | 100 nanoseconds |
| SSD read | 0.1 millisecond |
| Redis or an indexed query in the same data centre | 0.5–2 ms |
| Another continent and back | 150–250 ms |

## Load testing

`k6`, `Locust` or `oha`. Test a copy of production with realistic data, never the live system by surprise.

- **Load test:** normal and peak traffic · **Stress test:** where does it break? · **Soak test:** hours, to find memory leaks

## Vertical and horizontal

| | Bigger server | More servers |
|---|---|---|
| Good | No code changes | No single point of failure, almost no limit |
| Bad | Has a limit; one failure stops everything | The app must be **stateless** |

**Stateless** means: no sessions in memory, no uploads on local disk, no important data in global variables. Then any server can answer any request.

A **load balancer** spreads the requests (round robin, or least connections), checks health, and usually ends TLS. **Autoscaling** adds servers when the load rises.

## Scaling the database

In this order:

1. Indexes and better queries
2. Cache
3. **Connection pooling** (PgBouncer)
4. A bigger machine: databases go very far this way
5. **Read replicas:** copies for reading. They are slightly behind (**replication lag**), so a user may not see their own change. Read from the main server right after a write.
6. **Partitioning:** split one large table into pieces inside the same database, for example by month
7. **Sharding:** split across several databases by a key such as `customer_id`. Powerful and painful: joins and transactions across shards become hard. Leave this for last.

## When there's too much traffic

Rate limiting, **load shedding** (politely refuse with 503 instead of dying), backpressure and queues.

## Common mistakes

- Optimising what "feels slow" without measuring
- Testing with 100 rows when production has 10 million
- More app servers when the database is the bottleneck. This makes it *worse*.

## Example

[`example.py`](example.py): a profiler finds a slow function, and you see why averages lie.

## Exercise

Load-test your API from lesson 06 with one worker and then with four. Which resource reaches its limit first?

## Check yourself

1. You doubled the number of app servers and it got slower. Why?
2. A user changes their name and still sees the old one. Two possible causes?

<details><summary>Answers</summary>

1. The database was the bottleneck, and now it has twice as many connections.
2. A cache that wasn't cleared, or a read from a replica that is behind.
</details>

**Next:** [36 · Distributed systems](../36-distributed-systems/README.md)
