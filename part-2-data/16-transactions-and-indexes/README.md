# 16 · Transactions, locking and indexes

> **In one minute:** A **transaction** makes several changes happen all together or not at all. **Locks** stop two users from destroying each other's work. An **index** makes finding rows fast, and makes writing a little slower.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Transaction** মানে সব হবে, নয়তো কিছুই হবে না। এক account থেকে টাকা কেটে অন্যটায় যোগ হওয়ার মাঝে বিদ্যুৎ গেলেও টাকা হারাবে না।

**শেষ ticket এর সমস্যা:** দুজন একসাথে দেখল ১টা বাকি, দুজনই কিনে ফেলল। সমাধান: দেখা আর কমানো **এক statement** এ করো, `SET stock = stock - 1 WHERE stock > 0`।

**Index** হলো বইয়ের শেষের সূচিপত্র: খোঁজা দ্রুত হয়, কিন্তু নতুন কিছু লিখলে সূচিপত্রও বদলাতে হয়, তাই লেখা একটু ধীর।
</details>

🎥 Video 12

## Transactions: all or nothing

```sql
BEGIN;
UPDATE accounts SET balance = balance - 500 WHERE id = 1;
UPDATE accounts SET balance = balance + 500 WHERE id = 2;
COMMIT;      -- or ROLLBACK to cancel everything
```

If the power fails between the two updates, no money disappears.

**ACID**: **A**tomic (all or nothing) · **C**onsistent (rules hold) · **I**solated (others don't see half-done work) · **D**urable (after COMMIT it survives a crash).

## The lost update: the bug you must recognise

Two requests buy the last ticket at the same moment:

| Request A | Request B |
|---|---|
| reads stock = 1 | |
| | reads stock = 1 |
| writes stock = 0 ✅ | |
| | writes stock = 0 ✅ sold twice! |

A transaction alone does **not** stop this at the default level. Three fixes:

**1. Do it in one statement (best when possible)**
```sql
UPDATE tickets SET stock = stock - 1 WHERE id = 1 AND stock > 0;
-- 1 row changed → success.  0 rows → sold out.
```

**2. Pessimistic lock**: others wait for you
```sql
SELECT stock FROM tickets WHERE id = 1 FOR UPDATE;
```

**3. Optimistic lock**: check that nobody changed it
```sql
UPDATE docs SET body = :new, version = 6 WHERE id = 1 AND version = 5;
-- 0 rows → somebody was faster: reload and try again
```

Use optimistic when conflicts are rare (editing a profile), pessimistic when they are common (popular tickets).

## Isolation levels in PostgreSQL

| Level | You get |
|---|---|
| **Read committed** (default) | Each statement sees what is committed when it starts |
| **Repeatable read** | The whole transaction sees one frozen picture |
| **Serializable** | As if transactions ran one after another. Be ready to retry on error |

**Deadlock:** A holds row 1 and wants row 2; B holds row 2 and wants row 1. PostgreSQL cancels one of them. Prevent it by always locking in the same order, for example by smallest id.

Keep transactions **short**. Never send an email or call an API inside one.

## Indexes

Without an index, the database reads every row, like finding a word in a book without its index page.

```sql
CREATE INDEX ON orders (user_id, created_at DESC);
```

**When to add one:** columns in `WHERE`, `JOIN` and `ORDER BY` on large tables. PostgreSQL does **not** index foreign keys for you.

**Column order matters.** An index on `(user_id, created_at)` helps "orders of user 5, newest first" and "orders of user 5", but usually not "all orders from today". Think of a phone book sorted by surname, then first name.

> **PostgreSQL 18 and newer** can sometimes use such an index even without the first column (a *skip scan*). It helps most when the first column has only a few different values, so still put the column you always filter by first, and check with `EXPLAIN`.

| Type | For |
|---|---|
| B-tree (default) | `=`, `<`, `>`, sorting |
| GIN | JSONB, arrays, full-text search |
| Partial: `WHERE status = 'pending'` | A small part you ask for often |

**The cost:** each index takes disk space and slows every write. Remove unused ones.

## EXPLAIN: ask the database what it does

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE user_id = 5;
```

`Seq Scan` = reads the whole table (fine for a small one). `Index Scan` = uses an index. Compare estimated rows with actual rows: a big difference means outdated statistics, so run `ANALYZE`.

**An index isn't used when** you wrap the column in a function (`WHERE lower(email) = ...` needs an index on `lower(email)`) or search with a leading wildcard (`LIKE '%tea'`).

## Example

[`example.py`](example.py) sells a ticket twice on purpose, fixes it, and measures an index.

## Exercise

Add optimistic locking to a `documents` table and show that the second of two editors is refused.

Tried it yourself? → [Solution](../../solutions/16_optimistic_locking.py)

## Check yourself

1. Why does `stock = stock - 1 WHERE stock > 0` need no separate lock?
2. You have an index on `(country, city)`. Does it help `WHERE city = 'Sylhet'`?

<details><summary>Answers</summary>

1. One UPDATE checks and changes the row as a single step while holding its row lock.
2. Not well, because the index is sorted by country first. PostgreSQL 18 may still use it through a skip scan if there are few countries. If you often search by city alone, give city its own index.
</details>

**Next:** [17 · NoSQL](../17-nosql/README.md)
