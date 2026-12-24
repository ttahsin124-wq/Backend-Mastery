# 10 · REST API design

> **In one minute:** A good API is predictable. Nouns in the URL, HTTP methods for the verbs, correct status codes, and the same shape everywhere. Someone who knows one of your endpoints should be able to guess the next.

<details><summary><b>বাংলায় সহজ করে</b></summary>

ভালো API মানে একটা endpoint দেখেই পরেরটা আন্দাজ করা যায়। URL এ **বিশেষ্য** (`/orders`), কাজটা বোঝায় HTTP method।

**Cursor pagination:** বইয়ে bookmark রাখার মতো, "শেষ যেটা দেখেছি তার পর থেকে দাও"। নতুন item এলেও কিছু দুবার আসে না।

**Idempotency key:** bKash এ টাকা পাঠাতে গিয়ে net চলে গেলে আবার চাপলে যেন দুবার না কাটে। প্রতিটি কাজের একটা আলাদা নম্বর থাকে; একই নম্বর আবার এলে server পুরোনো ফলটাই ফেরত দেয়।
</details>

🎥 Video 11

## The pattern

| Do | Request | Success |
|---|---|---|
| List | `GET /orders` | 200 |
| Read one | `GET /orders/7` | 200 |
| Create | `POST /orders` | 201 + `Location` header |
| Change part | `PATCH /orders/7` | 200 |
| Replace | `PUT /orders/7` | 200 |
| Delete | `DELETE /orders/7` | 204 |
| An action | `POST /orders/7/cancel` | 200, or 202 if it runs later |

Plural nouns, lowercase, hyphens between words: `/order-items`. An empty list is `200` with `[]`, not 404.

**Design before code:** write down who uses it, the nouns, the actions, and an example request and response. Then code.

## Pagination

Never return "everything". A table with 50 rows today has 5 million later.

| | Offset: `?page=3&size=20` | Cursor: `?after=eyJpZCI6...` |
|---|---|---|
| Good | Simple; jump to page 7 | Fast on huge tables; stable while data changes |
| Bad | Slow for deep pages; items repeat or vanish when rows are added | Can't jump to page 7 |
| Use for | Admin screens | Feeds, infinite scroll, big data |

A cursor is "the last item I saw". The query becomes `WHERE id < :last_id ORDER BY id DESC LIMIT 20`, which an index answers quickly.

## Filter, sort, choose

`GET /products?category=tea&min_price=100&sort=-price`

Allow only a **fixed list** of sort fields. Putting user text straight into `ORDER BY` allows SQL injection.

## One error shape

There is a standard for it, called Problem Details (RFC 9457):

```json
{
  "type": "https://api.example.com/errors/out-of-stock",
  "title": "Out of stock",
  "status": 409,
  "detail": "Only 2 units of product 7 are left."
}
```

## Idempotency keys: safe retries for POST

The customer presses *Pay*. The server charges the card, but the answer is lost. The app tries again. Now they've paid twice.

The solution: the client creates a unique key and sends it with every retry of the same action.

```http
POST /payments
Idempotency-Key: 5f1c0c1e-...
```

The server saves the key with the result. Same key again → return the saved result, do nothing new. See [`example.py`](example.py).

In a real system the key goes in a database table with a UNIQUE constraint, saved in the same transaction as the payment.

## REST is not the only style

| Style | Choose it when |
|---|---|
| **REST** | Default. Public APIs, normal apps |
| **GraphQL** | Many different clients need different fields from connected data |
| **gRPC** | Your own services talk to each other and speed matters |
| **Webhooks** | The other side needs to know when something happens (lesson 30) |

## Common mistakes

- Verbs in URLs: `/getUsers`, `/deleteOrder`
- Using sequential ids in public URLs, which lets anyone count your orders. UUIDs avoid that, but **you still need permission checks**.
- Copying database tables directly into the API. Then you can't change a table without breaking clients.

## Exercise

Design the API for a simple food-delivery app: at least eight endpoints, with status codes for success and for two kinds of failure each.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-10)

## Check yourself

1. The network fails after `POST /payments`. How can the client retry safely?
2. Why can offset pagination show the same item twice?

<details><summary>Answers</summary>

1. Send the same idempotency key again.
2. A new row pushes everything down by one between loading page 1 and page 2.
</details>

**Next:** [11 · OpenAPI, Swagger UI and ReDoc](../11-openapi-swagger-redoc/README.md)
