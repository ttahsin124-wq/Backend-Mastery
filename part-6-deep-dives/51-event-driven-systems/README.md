# 51 · Event-driven systems: Kafka, CQRS, event sourcing, CDC

> **In one minute:** Instead of calling each other, services publish facts: "OrderPaid". Others react. This removes dependencies between services, but you must handle order, duplicates, delay and changing message formats.

<details><summary><b>বাংলায় সহজ করে</b></summary>

মসজিদের মাইক ভাবো: একবার ঘোষণা হলো, যার দরকার সে শুনল। ঘোষক জানে না কে কে শুনছে। এটাই **event**।

**RabbitMQ** হলো ডাকবাক্স: চিঠি নিলে বাক্স থেকে চলে যায়। **Kafka** হলো দৈনিক পত্রিকার archive: যে কেউ যেকোনো দিন থেকে পড়া শুরু করতে পারে, আর নিজের bookmark (**offset**) রাখে।

**Event sourcing:** ব্যাংকের খাতার মতো। শুধু শেষ balance নয়, প্রতিটি জমা আর তোলা লেখা থাকে। যোগ করলেই balance পাওয়া যায়।

**CQRS:** লেখার খাতা আর দেখার board আলাদা রাখা।
</details>

## Command, event, query

| | Example | Meaning |
|---|---|---|
| **Command** | `ShipOrder` | Please do this. Can be refused. One receiver. |
| **Event** | `OrderShipped` | This *happened*. Can't be refused. Zero or many readers. |
| **Query** | `GetOrder` | Tell me; changes nothing |

## Kafka in one picture

```mermaid
flowchart LR
    P[Producer] --> P0[partition 0: 0 1 2 3]
    P --> P1[partition 1: 0 1 2]
    P0 --> A1[billing, consumer 1]
    P1 --> A2[billing, consumer 2]
    P0 --> B1[analytics, consumer 1]
    P1 --> B1
```

- A **topic** is split into **partitions**. Order is guaranteed only *inside* a partition.
- The **key** decides the partition. Use `order_id` as key → all events of one order stay in order.
- A **consumer group** shares the partitions. More consumers than partitions → the rest do nothing.
- Each group remembers its **offset**. Save it *after* the work: at least once.
- **Lag** = how far a group is behind. Watch it.
- **Retention:** events stay for days, so you can read them again. **Log compaction** keeps the newest for each key.
- **Rebalancing:** when a consumer comes or goes, partitions are divided again.

RabbitMQ is often the better choice for jobs, flexible routing, priorities and delays. PostgreSQL with an outbox is enough for many teams.

## Delivery problems

| Problem | Answer |
|---|---|
| Duplicate | Idempotent consumer (lesson 36) |
| Wrong order | Same key; or a version number, and ignore older ones |
| **Poison message:** always crashes the consumer | A few tries, then a dead-letter topic |
| Consumer too slow | More partitions and consumers, batches |

## Formats change

Events live long, so treat them as a public API: add optional fields, don't remove or rename. A **schema registry** (Avro, Protobuf, JSON Schema) refuses incompatible changes. Include `id`, `type`, `version`, `occurred_at`; **CloudEvents** is a standard for this.

## Change data capture (CDC)

A tool such as **Debezium** reads the database's log (WAL) and publishes every change. No change in your code, nothing forgotten. Good for search indexes, caches and data warehouses. Better publish from an outbox table than your raw tables, or everybody will depend on your columns.

## CQRS and event sourcing

**CQRS:** one model for writing (rules), others for reading (fast screens), updated by events. The reading side is a little behind, so design the screen for it.

**Event sourcing:** events are the truth, and the state is calculated by replaying them. You get complete history and can answer "how was it on 3 March?". The price: changing old formats, **snapshots** for speed, and deleting personal data is hard. Use it for ledgers and similar cases, not for a blog.

They're independent. You can use one without the other.

## Stream processing

Calculating while data flows: "sales per minute". Difficult parts: **windows**, and events that arrive late (*event time* is different from *processing time*). Tools: Kafka Streams, Flink. **Batch processing** (every night) is simpler and often enough.

## Example

[`example.py`](example.py): a mini Kafka with partitions, groups and replay, plus a bank account built from events.

## Exercise

Add snapshots: save the state after every 100 events, so that loading reads at most 100 events.

Tried it yourself? → [Solution](../../solutions/51_snapshots.py)

## Check yourself

1. "Paid" and then "Cancelled" arrive in the wrong order. How do you prevent it in Kafka?
2. You have 3 partitions and 5 consumers in one group. What happens?

<details><summary>Answers</summary>

1. Give both the same key (`order_id`), so they're in the same partition.
2. Three work and two wait.
</details>

**Next:** [52 · Distributed algorithms](../52-distributed-algorithms/README.md)
