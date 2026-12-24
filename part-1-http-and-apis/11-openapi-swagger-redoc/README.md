# 11 · OpenAPI, Swagger UI and ReDoc

> **In one minute:** **OpenAPI** is a standard file that describes your whole API. **Swagger UI** turns that file into a page where you can try requests. **ReDoc** turns the same file into clean reading documentation. FastAPI makes all three for you.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**OpenAPI** হলো তোমার API এর পূর্ণ বিবরণ লেখা একটা ফাইল। **Swagger UI** (`/docs`) সেই ফাইল দেখে এমন পাতা বানায় যেখানে চেষ্টা করে দেখা যায়। **ReDoc** (`/redoc`) একই ফাইল থেকে পড়ার জন্য সুন্দর পাতা বানায়।

FastAPI type hint দেখে নিজেই ফাইলটা বানায়। কিন্তু কোন কোন **error** হতে পারে, সেটা তোমাকেই `responses=` দিয়ে লিখতে হবে।
</details>

🎥 Video 29

```mermaid
flowchart LR
    T[Type hints and Pydantic models] --> O["/openapi.json"]
    O --> S["/docs · Swagger UI"]
    O --> R["/redoc · ReDoc"]
    O --> G[Generated clients, mocks and tests]
```

## Swagger UI or ReDoc?

| | Swagger UI (`/docs`) | ReDoc (`/redoc`) |
|---|---|---|
| Try requests in the page | ✅ | ❌ in the free version |
| Best for | Developers building and testing | Partners reading the reference |

## Make the documentation really useful

```python
@app.post(
    "/orders",
    status_code=201,
    tags=["orders"],
    summary="Place an order",
    responses={409: {"model": Problem, "description": "Out of stock"}},
)
def place_order(order: OrderIn) -> OrderOut:
    """Reserves the stock and creates a **pending** order."""
```

- The docstring becomes the description, and Markdown works.
- `responses` documents failures. FastAPI can't guess those, and they are what people need most.
- `Field(description=..., examples=[...])` explains single fields.
- `deprecated=True` marks an endpoint that will go away.

## Design-first or code-first?

- **Code-first** (FastAPI): write code, the file is generated. It's always in step with the code. Good for one team.
- **Design-first:** agree on the OpenAPI file, then frontend and backend work at the same time. Good for many teams.

## What else the file can do

- **Generate a typed client** for TypeScript, Kotlin, Dart and others, so the frontend never guesses field names.
- **Detect breaking changes** by comparing the old and new file in CI.
- **Import into Postman**, Insomnia or Bruno.

## Production

Internal API? Turn the pages off, or put them behind a login:

```python
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
```

Hiding docs is tidiness, not security. Every endpoint still needs its own checks.

## Example

[`example.py`](example.py) builds a well-documented endpoint and reads the generated file.

## Exercise

Take your API from lesson 06. Add tags, summaries, examples and a documented 404. Compare `/docs` before and after.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-11)

## Check yourself

1. What is the relationship between Swagger UI and OpenAPI?
2. What does FastAPI not know unless you tell it?

<details><summary>Answers</summary>

1. OpenAPI is the description. Swagger UI is one program that displays it.
2. Your own error responses and what they mean.
</details>

**Next:** [12 · Architecture](../12-architecture/README.md)
