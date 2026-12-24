# 47 · Inside the database

> **In one minute:** A database writes to a log first, keeps old versions of rows so that readers don't wait, and reads fixed-size pages from disk. With these three facts you can explain most surprising behaviour.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**WAL:** দোকানদার আগে ছোট খাতায় টুকে রাখে "রহিম ৫০০ টাকা", পরে বড় খাতায় গুছিয়ে লেখে। বিদ্যুৎ গেলে ছোট খাতা দেখে সব ফিরে পাওয়া যায়।

**MVCC:** কেউ একটা পাতা বদলালে পুরোনো পাতাটা সাথে সাথে ফেলে দেওয়া হয় না। যে পড়ছিল সে পুরোনোটাই পড়তে থাকে, তাই কাউকে অপেক্ষা করতে হয় না।

**VACUUM:** পরে ঝাড়ুদার এসে যে পাতাগুলো আর কারো লাগবে না সেগুলো সরায়। একটা transaction ঘণ্টার পর ঘণ্টা খোলা রাখলে ঝাড়ুদার কাজ করতে পারে না, তাই database ফুলে যায়।
</details>

## Pages

PostgreSQL stores rows in **pages** of 8 kB and keeps popular ones in memory (`shared_buffers`, plus Linux's cache). Reading one row means reading its page. That's why a random read from disk costs much more than reading neighbours.

## Write-ahead log (WAL)

1. Write the change to the log, and `fsync` it → *committed*
2. Change the real pages later (**checkpoint**)

After a crash, the log is replayed. The same log feeds **replicas**, **point-in-time recovery** and **change data capture** (lesson 51).

## MVCC: readers don't block writers

An `UPDATE` in PostgreSQL writes a **new version** of the row and marks the old one as finished. Each transaction sees the versions that belong to its snapshot.

Consequences:
- Readers and writers don't wait for each other
- Every update leaves a **dead row**. **VACUUM** makes that space reusable; autovacuum does it for you.
- **A long open transaction stops the cleaning**, and tables grow (**bloat**). Look for `idle in transaction`.
- `SELECT count(*)` must look at many rows, because visibility depends on who asks

## B-tree or LSM-tree?

| | B-tree | LSM-tree |
|---|---|---|
| Used by | PostgreSQL, MySQL, SQLite | Cassandra, RocksDB, ScyllaDB |
| Writing | Changes pages in place | Collects in memory, writes sorted files, merges later (**compaction**) |
| Best for | Reading, mixed use | Very many writes |

A B-tree is wide and flat: three or four levels are enough for hundreds of millions of rows. So a lookup reads only a few pages.

## How a query runs

parse → **plan** (which way is cheapest? based on statistics) → execute

| Join | Good when |
|---|---|
| Nested loop | One side is small and the other has an index |
| Hash join | Both large, compared with `=` |
| Merge join | Both already sorted |

An **index-only scan** answers from the index alone: `CREATE INDEX ON orders (user_id) INCLUDE (amount)`.

## Materialized views

A saved query result, for heavy reports:

```sql
CREATE MATERIALIZED VIEW daily_sales AS
  SELECT date_trunc('day', created_at) AS day, sum(amount) AS total FROM orders GROUP BY 1;
CREATE UNIQUE INDEX ON daily_sales (day);
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_sales;
```

A normal **view** saves only the query, not the result.

## Replication

| | Synchronous | Asynchronous |
|---|---|---|
| Commit waits for the replica | Yes | No |
| If the main server dies | Nothing is lost | The last moments can be lost |

**Failover** makes a replica the new main server. The danger is **split brain**: two servers both think they're the main one. Tools such as Patroni or a managed database handle that.

## Useful questions to PostgreSQL

```sql
SELECT pid, state, now() - xact_start AS age, query
  FROM pg_stat_activity WHERE state <> 'idle' ORDER BY age DESC;      -- who is busy?
SELECT relname, n_live_tup, n_dead_tup FROM pg_stat_user_tables;      -- dead rows
SELECT relname, indexrelname, idx_scan FROM pg_stat_user_indexes WHERE idx_scan = 0;  -- unused
```

The extension **`pg_stat_statements`** lists the queries that use the most total time. Turn it on in every project.

## Example

[`example.py`](example.py) builds a tiny key-value database with a log, survives a crash, and shows snapshots.

## Exercise

Add **compaction** to the example: rewrite the log so that it contains only the newest value of each key.

Tried it yourself? → [Solution](../../solutions/47_log_compaction.py)

## Check yourself

1. A table has 1 million rows but uses the space of 10 million. Why?
2. Why is one `INSERT` with 1,000 rows much faster than 1,000 separate commits?

<details><summary>Answers</summary>

1. Bloat: dead rows, perhaps because a long transaction stops VACUUM.
2. One commit means waiting for the disk once instead of 1,000 times (and fewer round trips).
</details>

**Next:** [48 · Data modelling](../48-data-modelling/README.md)
