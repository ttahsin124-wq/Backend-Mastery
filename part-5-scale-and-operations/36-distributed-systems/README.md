# 36 · Distributed systems, microservices and messaging

> **In one minute:** As soon as your data or work lives on two computers, the network between them will fail. **Start with one well-organised application (a modular monolith).** Split only when you have a clear reason, and learn the patterns that keep data correct across the gap.

<details><summary><b>বাংলায় সহজ করে</b></summary>

দুটো computer এর মাঝের network একদিন ভাঙবেই। তাই প্রথমে **একটাই গোছানো app** (modular monolith) বানাও। স্পষ্ট কারণ ছাড়া microservice করবে না।

**Outbox:** order save হলো, কিন্তু খবর পাঠানোর আগে server বন্ধ হয়ে গেল। সমাধান: order আর খবর দুটোই এক transaction এ database এ লেখো, পরে আলাদা program খবরটা পাঠাবে।

**Saga:** ভ্রমণের plane, hotel, গাড়ি বুক করছ। গাড়ি না পেলে আগের দুটো বাতিল করতে হয়। প্রতিটি ধাপের একটা উল্টো ধাপ থাকে।
</details>

## Monolith or microservices?

| | Modular monolith | Microservices |
|---|---|---|
| Deployment | One | Many |
| A call between parts | A function call: fast, can't "half fail" | A network call: slow, can fail |
| Transactions | Simple | Hard |
| Good when | Almost always at the start | Many teams block each other; parts need very different scaling |

The worst result is the **distributed monolith**: many services that must all be deployed together. You pay every cost and get no benefit.

Good borders follow the **business** (orders, payments, delivery), not technical layers. Each service owns its data, and nobody else reads its tables.

## How services talk

| | Synchronous | Asynchronous |
|---|---|---|
| How | REST, **gRPC** | Events through a broker |
| If the other side is down | You fail too | The message waits |
| Use for | "I need the answer now" | "This happened" |

**gRPC:** you describe functions in a `.proto` file, and code is generated for each language. Binary, over HTTP/2, supports streaming. Very good between your own services; browsers need a helper.

**GraphQL:** the client asks for exactly the fields it wants from one endpoint. Good for many different screens. Watch out for N+1 (solved by a *dataloader*), harder caching, and very expensive queries, which need a depth or cost limit.

## Queue or log?

| | RabbitMQ / SQS | Kafka |
|---|---|---|
| Model | A **queue**: a message disappears when done | A **log**: messages stay, readers remember their position |
| Good for | Jobs | Event streams, many readers, reading history again |
| Order | Limited | Guaranteed inside one partition |

## The dual-write problem and the outbox

```python
db.commit()                 # ✅ order saved
broker.publish("order_paid")   # 💥 crash here: nobody ever hears about it
```

You can't commit to two systems at once. The solution is the **transactional outbox**:

```mermaid
flowchart LR
    A[API] -->|one transaction| D[(orders + outbox)]
    R[Relay] -->|reads unsent rows| D
    R -->|publish, then mark as sent| B{{Broker}}
    B --> C[Consumer<br/>remembers seen ids]
```

The order and the message are saved together or not at all. The relay may publish twice, so consumers must be idempotent (**inbox**: save each processed id).

## Saga: a transaction across services

Order → payment → stock. If stock fails, you can't roll back the payment service. You run a **compensating action**: refund. A **saga** is this list of steps and their opposites. It can be directed by one service (*orchestration*, easier to follow) or by events (*choreography*).

## More patterns by name

- **API gateway:** one entrance for login, rate limits and routing
- **Service discovery:** finding the current address of a service
- **CQRS:** different models for writing and reading
- **Event sourcing:** store every event and calculate the state from them. Powerful for ledgers, too much for most apps.
- **Distributed lock:** use with care. A process can pause and wake up after its lock has expired. Use a **fencing token** (an increasing number checked by the storage) where correctness matters.
- **Consensus (Raft):** how several servers agree on one leader. You use it through tools like etcd.

## The eight false beliefs

The network is reliable · latency is zero · bandwidth is infinite · the network is secure · the layout never changes · there is one administrator · transport is free · the network is all the same. Every one of them will cost you a night one day.

**Clocks** on two computers never agree exactly. Don't use timestamps to decide which of two events was first across servers.

## Example

[`example.py`](example.py): an outbox that survives a crash, and a consumer that survives a duplicate.

## Exercise

Write a saga for booking a trip (flight, hotel, car) where the car fails, and undo the other two.

Tried it yourself? → [Solution](../../solutions/36_trip_saga.py)

## Check yourself

1. Why does the outbox need idempotent consumers?
2. Two developers want eight microservices for a new app. Your advice?

<details><summary>Answers</summary>

1. The relay can crash after publishing and before marking the row, so it publishes again.
2. One modular monolith with clear borders. Split later, when there's a real reason.
</details>

**Next:** [37 · The Twelve-Factor App](../37-twelve-factor-app/README.md)
