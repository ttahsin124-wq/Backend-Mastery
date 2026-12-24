# 12 · Architecture: controllers, services, repositories, middleware, context

> **In one minute:** Split code by the *reason it changes*. The **controller** knows HTTP. The **service** knows business rules. The **repository** knows the database. **Middleware** does work that every request needs. **Dependency injection** connects them.

<details><summary><b>বাংলায় সহজ করে</b></summary>

কাজ ভাগ করে দাও:

- **Controller:** শুধু HTTP বোঝে (ওয়েটার)
- **Service:** ব্যবসার নিয়ম জানে (রাঁধুনি)
- **Repository:** database এর সাথে কথা বলে (ভাঁড়ার রক্ষক)

পরীক্ষা করার উপায়: service টা কি website ছাড়া একটা সাধারণ script থেকেও চালানো যায়? গেলে ভাগ ঠিক আছে।

**Dependency injection** মানে function নিজে জিনিস বানায় না, চেয়ে নেয়। তাই test এ আসল database এর বদলে নকল দেওয়া যায়।
</details>

🎥 Video 10

## The layers

```mermaid
flowchart TB
    R[Request] --> M[Middleware<br/>request id, logging, CORS]
    M --> C[Controller / handler<br/>reads HTTP, returns HTTP]
    C --> S[Service<br/>business rules]
    S --> P[Repository<br/>data access]
    P --> D[(Database)]
```

| Layer | Knows about | Must not know about |
|---|---|---|
| Controller | Status codes, request, response | SQL |
| Service | Rules: "you can't order more than the stock" | HTTP, SQL |
| Repository | Tables, queries | Business rules |

**A test for good layers:** could you call the service from a command-line script or a background job, without pretending there is an HTTP request? If yes, the layers are right.

For a small CRUD app with no rules, three layers may be too much. Start simple and split when a function does two jobs.

## Middleware

Code that wraps every request, like layers of an onion:

```
request  → CORS → request id → logging → handler
response ← CORS ← request id ← logging ← handler
```

Good uses: request ids, access logs, timing, CORS, compression. Bad use: business rules, or anything only some routes need. For those, use a dependency.

## Request context

Some values belong to one request: request id, current user, deadline. Passing them through ten functions is painful, and a global variable would mix users together. Python's `contextvars.ContextVar` gives **each request its own value**, even in async code. This is how a log line deep inside the code knows its request id.

Keep it for cross-cutting things like ids. Don't hide business inputs there.

## Dependency injection

Instead of creating what it needs, a function **asks** for it.

```python
def get_service(repo: RepoDep) -> OrderService:
    return OrderService(repo)

ServiceDep = Annotated[OrderService, Depends(get_service)]

@app.post("/orders")
def create(order: OrderIn, service: ServiceDep): ...
```

Benefits: tests can swap the real database for a fake one, setup lives in one place, and cleanup is automatic when the dependency uses `yield`.

FastAPI dependencies have **scopes**: by default one per request; `Depends(..., scope="lifespan")` creates it once at startup and closes it at shutdown, which is right for connection pools and HTTP clients.

## Folder structure for a real project

```
app/
├── main.py          creates the app, joins the routers
├── config.py        settings
├── db.py            engine and session
├── orders/
│   ├── router.py    controller
│   ├── schemas.py   Pydantic models
│   ├── service.py   rules
│   ├── repository.py
│   └── models.py    database tables
└── users/ ...
```

Group by **feature**, not by type. When you work on orders, everything is in one folder.

## Common mistakes

- `raise HTTPException` inside a service. Raise your own `OutOfStock` and translate it at the edge (lesson 13).
- Passing the `Request` object deep into the code.
- "Fat controllers" with 200 lines.

## Example

[`example.py`](example.py): all layers in one file, with a request id that travels by itself and a fake repository in a test.

## Exercise

Take any function you wrote that contains both a query and a rule, and split it into three layers.

Tried it yourself? → [Solution](../../solutions/12_three_layers.py)

## Check yourself

1. Which layer answers "only the owner may cancel an order"?
2. Why not store the current user in a global variable?

<details><summary>Answers</summary>

1. The service, because it is a business rule and must hold wherever it's called from.
2. Requests run at the same time, so one user's request would see another user.
</details>

**Next:** [13 · Error handling](../13-error-handling/README.md)
