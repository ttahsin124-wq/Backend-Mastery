# 07 · Routing

> **In one minute:** Routing maps **method + path** to one function. `GET /users` and `POST /users` are two different routes.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Routing মানে ঠিকানা দেখে চিঠি সঠিক টেবিলে পাঠানো। **Method + path** মিলে একটা ঠিকানা।

- **Path parameter:** *কোনটা* চাই → `/users/42`
- **Query parameter:** *কীভাবে* দেখতে চাই → `?status=paid&page=2`

FastAPI উপর থেকে নিচে মেলায়। তাই `/users/me` অবশ্যই `/users/{user_id}` এর **আগে** লিখতে হবে।
</details>

🎥 Video 6

## The pieces of a URL

```
https://api.example.com/v1/users/42/orders?status=paid&page=2
                        └┬┘└──┬─┘└┬┘└──┬──┘└────────┬───────┘
                     version  │  path param         query params
                         resource     nested resource
```

| Kind | Use it for | Example |
|---|---|---|
| **Path parameter** | *Which* thing | `/users/42` |
| **Query parameter** | *How* to show things: filter, sort, page | `?status=paid&page=2` |
| **Body** | Data to create or change | JSON in POST/PATCH |
| **Header** | Information about the request | `Authorization` |

Rule of thumb: if removing it makes the URL meaningless, it's a path parameter. If the URL still makes sense, it's a query parameter.

## Order matters

FastAPI checks routes from top to bottom.

```python
@app.get("/users/me")          # must come first
@app.get("/users/{user_id}")   # otherwise "me" is read as a user_id
```

## Split a growing app with `APIRouter`

```python
router = APIRouter(prefix="/users", tags=["users"])

@router.get("/{user_id}")
def read_user(user_id: int): ...

app.include_router(router, prefix="/v1")    # → GET /v1/users/{user_id}
```

One router per topic (users, orders, payments), each in its own file.

## Versioning

A **breaking change** is anything that can break an existing client: removing or renaming a field, changing a type, making an optional field required. Adding an optional field is usually safe.

When you must break something, put a version in the path (`/v1`, `/v2`), keep the old one working, announce an end date, then remove it. Mobile apps make this important, because you can't force people to update.

## Nesting

`/users/42/orders` is good. `/users/42/orders/7/items/3/reviews` is painful. After one level, use the item's own address: `/orders/7/items`.

## Example

[`example.py`](example.py): path and query parameters, route order, versions and a router.

## Exercise

Design the URLs for a library: list books, filter by author, one book, borrow a book, all books borrowed by one member.

<details><summary>One good answer</summary>

`GET /books?author=...` · `GET /books/{id}` · `POST /loans` with `{"book_id": 1}` · `GET /members/{id}/loans`

Borrowing creates a *loan*. Finding the hidden noun often solves awkward URLs.
</details>

## Check yourself

1. `GET /reports?id=5` or `GET /reports/5`?
2. Is adding a new field to a response a breaking change?

<details><summary>Answers</summary>

1. `/reports/5`, because the id says *which* report.
2. Usually not. Clients should ignore fields they don't know.
</details>

**Next:** [08 · Serialization and Pydantic](../08-serialization-and-pydantic/README.md)
