# 48 · Data modelling in real projects

> **In one minute:** Code can be rewritten in a week; a bad data model stays for years. Decide early: what are the ids, how do we delete, who changed what, how do we separate customers, and which personal data do we really need?

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Normalization:** একই তথ্য এক জায়গায় রাখো। শিক্ষকের ফোন নম্বর ৫০টা class এর সারিতে লিখলে, নম্বর বদলালে ৫০ জায়গায় ঠিক করতে হবে।

**Multi-tenancy:** এক building এ অনেক ভাড়াটিয়া। সবার আলাদা তালা লাগবে, যেন এক স্কুল কখনো অন্য স্কুলের data না দেখে। **Row-level security** হলে তালাটা database নিজেই লাগায়, developer ভুলে গেলেও।

**Soft delete:** ফেলে না দিয়ে recycle bin এ রাখা। **Audit log:** CCTV এর মতো, কে কখন কী বদলেছে তার রেকর্ড।

মানুষের ব্যক্তিগত তথ্য যত কম রাখবে তত ভালো। যা রাখোনি তা চুরি হতে পারে না।
</details>

## Normal forms, without the theory book

| Form | Rule | Broken example |
|---|---|---|
| **1NF** | One value per cell | `phones = "017..., 018..."` |
| **2NF** | Depends on the *whole* key | `(order_id, product_id) → product_name` |
| **3NF** | Depends on *nothing but* the key | `class → teacher_id → teacher_phone` |

Reach 3NF first. **Denormalize** (copy on purpose) only with a measured reason, and write down who keeps the copy correct.

## Which id?

| | Good | Bad |
|---|---|---|
| `BIGINT` identity | Small, fast | Can be guessed; shows how many you have |
| UUIDv4 (random) | Can't be guessed; made anywhere | Random order is hard on large indexes |
| **UUIDv7** (time + random) | Made anywhere, sorted by time | Shows the creation time; 16 bytes |

PostgreSQL 18 has `uuidv7()`, and Python has `uuid.uuid7()` from version 3.14. A common solution: `BIGINT` inside, and a random public code outside (as in the capstone). **An id is never a permission.**

## Deleting

| Way | Use |
|---|---|
| Hard delete | Default; required when a person asks for deletion of their data |
| Soft delete (`deleted_at`) | Undo, history |
| Archive table | Old data that's rarely read |

Soft delete has traps: every query must remember `WHERE deleted_at IS NULL`, and `UNIQUE(email)` blocks a new account with the old address. Solution: a partial index.

```sql
CREATE UNIQUE INDEX ON users (email) WHERE deleted_at IS NULL;
```

Foreign keys: `ON DELETE RESTRICT` (refuse), `CASCADE` (delete the children too), `SET NULL`. Choose on purpose.

## Who changed what?

An **audit log** is a table that only grows: who, when, what, old value, new value, request id. Write it in the **same transaction**. The app's database user gets no right to `UPDATE` or `DELETE` it.

## Many customers in one system (multi-tenancy)

| Model | Isolation | Cost |
|---|---|---|
| Shared tables with `tenant_id` | Weakest, needs care | Lowest |
| One schema for each | Better | Migrations × N |
| One database for each | Strongest | Highest |

For shared tables let PostgreSQL enforce it with **row-level security**:

```sql
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
ALTER TABLE invoices FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant ON invoices
  USING (tenant_id = current_setting('app.tenant')::bigint);
-- at the start of every transaction:
SELECT set_config('app.tenant', '42', true);
```

If the setting is missing, the query fails or finds nothing, which is what you want: closed by default. `true` limits the setting to this transaction, which matters with a connection pool. Superusers and roles with `BYPASSRLS` ignore policies, so the app must use a normal role. Put `tenant_id` first in your indexes.

## Personal data

- Collect only what you need, and write down why and for how long
- Be able to **export** and **delete** one person's data, including files, logs, search index and backups (which expire)
- **Never use real customer data on laptops.** Use generated **seed data**, or anonymise properly. Replacing names isn't enough, because birthday + postcode + gender often identifies one person.
- Laws such as the GDPR may apply depending on where your *users* live. Ask someone who knows the law.

## Other questions to settle early

- **Money:** amount *and* currency. Not every currency has two decimals.
- **Time:** UTC for moments. For future local events ("class at 9:00") store the local time and the zone name, because rules can change.
- **Names:** one field `full_name`. Many people don't have a "first" and a "last" name.
- **Hierarchies** (categories, comments): `parent_id` + `WITH RECURSIVE`
- **Status:** text with `CHECK`, or a small table

## Example

[`example.py`](example.py): UUIDv7 made by hand, soft delete with a partial index, an audit log by trigger, and a tree.

## Exercise

Design tables for a school system used by 200 schools: students, classes, attendance, fees. Where is `tenant_id`? What must be UNIQUE?

Tried it yourself? → [Solution](../../solutions/48_school_schema.py)

## Check yourself

1. Why is `UNIQUE(email)` wrong in a system with many tenants?
2. Which id would you put into a public URL?

<details><summary>Answers</summary>

1. The same person may exist in two schools. Use `UNIQUE(tenant_id, email)`.
2. A random one, together with a permission check.
</details>

**Next:** [49 · GraphQL](../49-graphql/README.md)
