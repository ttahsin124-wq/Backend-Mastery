# 49 · GraphQL

> **In one minute:** With GraphQL the client writes down exactly which fields it wants, and gets them from one endpoint in one request. That is great for many different screens. The price is more work on the server: N+1 queries, caching and protection against huge queries.

<details><summary><b>বাংলায় সহজ করে</b></summary>

REST হলো **set menu**: যা আছে পুরোটাই আসবে, কিছু লাগুক বা না লাগুক। GraphQL হলো **buffet**: যা যা চাও শুধু তাই প্লেটে নাও।

Mobile app এ শুধু নাম আর ছবি দরকার, website এ সব দরকার। GraphQL এ দুজনেই একই endpoint থেকে নিজের মতো নিতে পারে।

কিন্তু কেউ যদি বলে "পুরো buffet টা দাও, আর তার ভেতরে আবার পুরো buffet", তাহলে রান্নাঘর শেষ। তাই **সীমা (depth, cost)** দিতেই হবে।
</details>

## How it looks

```graphql
query {
  author(id: 1) {
    name
    books(first: 2) { title }
  }
}
```

The answer has the same shape. Three kinds of operation: **query** (read), **mutation** (change), **subscription** (live updates, usually over WebSocket).

| REST problem | GraphQL's answer |
|---|---|
| **Over-fetching:** 40 fields, you need 3 | Ask for 3 |
| **Under-fetching:** three requests for one screen | One request |

## Server with Strawberry and FastAPI

```python
@strawberry.type
class Author:
    id: int
    name: str

    @strawberry.field
    async def books(self) -> list["Book"]: ...     # a resolver
```

A **resolver** is a function that fills one field. The **schema** is the contract, similar to OpenAPI.

## The four problems you must solve

**1. N+1.** 20 authors → `books` runs 20 times → 20 queries. A **DataLoader** waits a moment, collects all ids and asks the database once.

**2. Expensive queries.** `author { books { author { books { ... } } } }`. Limit the **depth**, count the **cost**, limit page sizes and set a timeout. For your own apps you can allow only **known queries** (*persisted* or *trusted documents*).

**3. Authorization.** One object can be reached by many paths, so check in the business layer, not only at the entrance.

**4. Errors and caching.** An answer is often `200` even when part of it failed; look in `errors`. Since most requests are `POST` to one URL, HTTP caching needs extra work.

In production, consider turning off **introspection** and the web editor for private APIs. As with hidden docs, that isn't security by itself.

## When to choose it

| Choose GraphQL | Stay with REST |
|---|---|
| Many clients with different needs | One or two clients |
| Data with many connections | Simple CRUD, files, public API |
| A team that can care for it | Small team |

**Backend for frontend (BFF)** is another answer: a small API for each client.

**Federation** joins the schemas of several services into one.

## Example

[`example.py`](example.py): FastAPI + Strawberry, N+1 measured and solved, a depth limit, and a mutation.

## Exercise

Add `reviews` to `Book` with a second DataLoader. A query for authors → books → reviews must need exactly three database reads.

Tried it yourself? → [Solution](../../solutions/49_graphql_reviews.py)

## Check yourself

1. The status is 200, but the app shows an error. Why?
2. Why is limiting requests per minute not enough for GraphQL?

<details><summary>Answers</summary>

1. GraphQL reports problems in the `errors` field of the body.
2. One request can be as expensive as 10,000 others. Limit the cost.
</details>

**Next:** [50 · gRPC](../50-grpc/README.md)
