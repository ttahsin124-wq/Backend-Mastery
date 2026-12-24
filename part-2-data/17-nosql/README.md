# 17 · NoSQL and choosing a database

> **In one minute:** "NoSQL" is a group of very different databases, each giving up something to be excellent at one thing. Start with PostgreSQL. Add another when you can name the exact problem it solves.

<details><summary><b>বাংলায় সহজ করে</b></summary>

NoSQL এক জিনিস নয়, অনেক রকম database এর একটা দল। প্রত্যেকটা একটা কাজে খুব ভালো, আর তার জন্য অন্য কিছু ছাড়ে।

সহজ নিয়ম: **PostgreSQL দিয়ে শুরু করো।** অন্যটা তখনই যোগ করো যখন ঠিক কোন সমস্যার জন্য লাগছে তা বলতে পারো।

**Eventual consistency:** Facebook এ like সংখ্যা এক ফোনে ১০, আরেকটায় ১১ দেখাল, একটু পরে মিলে গেল। Like এর জন্য ঠিক আছে, ব্যাংকের balance এর জন্য নয়।
</details>

## The families

| Family | Examples | Excellent at | Weak at |
|---|---|---|---|
| **Key–value** | Redis, Valkey, DynamoDB | One item by key, extremely fast | Searching by anything else |
| **Document** | MongoDB, Firestore | Nested data read as one piece | Many-way relationships |
| **Wide column** | Cassandra, ScyllaDB | Enormous write volume | Flexible queries |
| **Graph** | Neo4j | "Friends of friends of friends" | Ordinary reports |
| **Time series** | TimescaleDB, InfluxDB | Sensor data, metrics | General data |
| **Search** | Elasticsearch, OpenSearch | Text search, ranking | Being the main source of truth |
| **Vector** | pgvector, Qdrant | "Find similar meaning", AI search | Exact lookups |
| **Analytics (OLAP)** | ClickHouse, BigQuery | Sums over billions of rows | Many small updates |

## SQL or document?

The same order as a document:

```json
{
  "_id": "o-981",
  "customer": {"id": 5, "name": "Rahim"},
  "items": [{"name": "Tea", "quantity": 2, "price": 2000}]
}
```

One read gives everything. But if Rahim changes his name, it is copied into every one of his orders.

- In SQL you design around the **data** and can ask new questions later.
- In a document database you design around the **questions you already know**.

**Middle way:** PostgreSQL's `JSONB` column stores documents inside a relational table, with indexes. That covers most "we need flexible fields" cases.

## The CAP theorem without confusion

When the network between database servers breaks, a distributed database must choose:

- **Consistency:** refuse to answer rather than give old data (a bank balance)
- **Availability:** answer, maybe with old data (a like counter)

It is only a choice *during a network failure*. **Eventual consistency** means copies may differ for a moment and then agree.

## How to decide

1. Is it ordinary business data with relationships? → PostgreSQL
2. Do you need temporary data at very high speed? → add Redis
3. Do users need real text search? → try PostgreSQL first (lesson 19), then a search engine
4. Do you write more than one big server can take? → now study the others

Every extra database needs backups, monitoring, updates and somebody who understands it.

## Exercise

Choose a database for each, and defend the choice: a bank ledger; a shopping cart; a chat app's messages; GPS positions from 10,000 buses; a product catalogue where every category has different fields.

<details><summary>Reasonable answers</summary>

Ledger: PostgreSQL. Cart: Redis or PostgreSQL. Messages: PostgreSQL at first, wide-column at giant scale. GPS: time series (TimescaleDB is a PostgreSQL extension). Catalogue: PostgreSQL with JSONB, or a document database.
</details>

## Check yourself

1. What does "eventual consistency" allow that a bank would dislike?
2. When is copying data into a document a good idea?

<details><summary>Answers</summary>

1. Reading an old balance for a short time.
2. When it is read together very often and changes rarely, or when you want the value as it was at that time.
</details>

**Next:** [18 · Caching with Redis](../18-caching-redis/README.md)
