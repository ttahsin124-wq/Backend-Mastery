# 25 · Logging, monitoring and observability

> **In one minute:** When something breaks at night, you can't attach a debugger to production. **Logs** tell what happened, **metrics** tell how much and how often, **traces** tell where the time went. **structlog** writes logs that a computer can search.

<details><summary><b>বাংলায় সহজ করে</b></summary>

আসল server এ বসে `print` দিয়ে খোঁজা যায় না। তিনটা জিনিস সাহায্য করে:

- **Metrics:** জ্বর আছে কিনা (কত error, কত ধীর)
- **Traces:** ব্যথা কোথায় (কোন ধাপে সময় গেল)
- **Logs:** কারণ কী (ঠিক কী ঘটেছিল)

**structlog** এ বাক্য নয়, data লেখো, তাহলে পরে খোঁজা যায়। প্রতিটি লাইনে **request id** থাকলে হাজার লাইনের মধ্যে এক জনের পুরো গল্পটা আলাদা করা যায়। Password বা token কখনো log এ লিখবে না।
</details>

🎥 Video 18

## The three signals

| Signal | Answers | Example |
|---|---|---|
| **Metrics** | Is something wrong? | Error rate rose to 4% |
| **Traces** | Where? | 1.8 of 2 seconds were spent in the payment service |
| **Logs** | Why? | `card_declined provider=x order_id=981` |

You usually go in that order: alert → trace → log.

## Structured logging with structlog

```python
print(f"User {user_id} bought {product}")                       # ❌ text for humans only
log.info("order_created", user_id=42, order_id=981, amount=5000) # ✅ data
```

As JSON you can ask: "all `order_created` events above 10,000 in the last hour". With plain text you write a fragile pattern each time.

**Bind the context once** and it appears in every line of that request:

```python
structlog.contextvars.bind_contextvars(request_id=..., user_id=...)
```

Use a coloured console format on your laptop and JSON in production. Write logs to **stdout** and let the platform collect them.

## Levels

| Level | Use |
|---|---|
| DEBUG | Details while developing |
| INFO | Normal important events |
| WARNING | Strange, but handled (a retry succeeded) |
| ERROR | Something failed and someone should look |
| CRITICAL | The service can't work |

If ERROR appears all day and nobody reacts, it isn't an ERROR.

**Never log** passwords, tokens, card numbers or full personal data. Logs are copied to many places and read by many people.

## Metrics

Types: **counter** (only goes up), **gauge** (up and down), **histogram** (distribution, for example response times).

What to measure:
- **RED** for services: **R**ate, **E**rrors, **D**uration
- **USE** for resources: **U**tilisation, **S**aturation, **E**rrors

**Percentiles, not averages.** If 95 requests take 50 ms and 5 take 6 s, the average is about 350 ms, which describes nobody. "p95" is the time within which 95% of requests finish.

**Careful with labels:** a label such as `user_id` creates one series per user and can bring down your metrics server. Use the route template `/users/{id}`, not the real path.

## Traces

A **trace** follows one request through all services. Each step is a **span**. Services pass the id in the `traceparent` header. **OpenTelemetry** is the standard, and recent FastAPI versions have it built in; tools such as Jaeger, Tempo or a paid service show the result.

## Alerts and targets

- **SLI:** what you measure (share of requests that succeed under 300 ms)
- **SLO:** your target (99.9% in 30 days, which allows about 43 minutes of failure)
- **SLA:** a contract with penalties

Alert on what **users feel** (errors, slowness), not on every busy CPU. Every alert should need a human, and should say what to do first.

## Typical free setup

Prometheus (metrics) + Grafana (dashboards) + Loki (logs) + Tempo (traces), and Sentry or a similar tool for exceptions.

## Example

[`example.py`](example.py): JSON logs with a request id, automatic hiding of secrets, and Prometheus metrics at `/metrics`.

## Exercise

Add a counter `orders_created_total` and a log event for a slow request (over 500 ms).

Tried it yourself? → [Solution](../../solutions/25_slow_requests.py)

## Check yourself

1. Average response time is fine but users complain. What do you look at?
2. Why put the request id into every log line?

<details><summary>Answers</summary>

1. p95 and p99, and split by route.
2. Many requests write logs at the same time. The id lets you read one story from beginning to end.
</details>

**Next:** [26 · Graceful shutdown](../26-graceful-shutdown/README.md)
