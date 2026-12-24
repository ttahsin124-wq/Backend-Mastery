# 08 · Serialization and Pydantic

> **In one minute:** **Serialization** turns an object in memory into text or bytes that can travel. **Deserialization** turns it back. **Pydantic** does both in Python and checks the data on the way in.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Python এর object শুধু তোমার program এর memory তে থাকে, JavaScript সেটা পড়তে পারে না। তাই object কে text এ বদলাতে হয় (**serialization**), আবার text থেকে object এ ফেরাতে হয় (**deserialization**)। যেমন বাসা বদলের সময় আসবাব খুলে box এ ভরা, আর নতুন বাসায় গিয়ে আবার জোড়া লাগানো।

Input আর output এর জন্য **আলাদা model** রাখবে। এক model ব্যবহার করলে password hash বাইরে চলে যেতে পারে, বা কেউ `is_admin: true` পাঠিয়ে দিতে পারে।
</details>

🎥 Video 7

## Why is it needed?

A Python object lives in one program's memory. A JavaScript app can't read it. Both sides need a common format.

| Format | Strong point | Weak point | Used for |
|---|---|---|---|
| **JSON** | Every language, human-readable | Bigger, few types | Public APIs |
| **Protobuf** | Small, fast, strict schema | Not human-readable | Service to service (gRPC) |
| **CSV** | Opens in Excel | No types, no nesting | Exports |
| **XML** | Old enterprise systems use it | Long | Banks, SOAP |

## What JSON can't say

JSON has only string, number, boolean, null, list and object. So you need agreements:

| Python | Send as |
|---|---|
| `datetime` | ISO 8601 text with a zone: `"2026-01-31T10:00:00Z"` |
| `Decimal` (money) | text `"19.99"`, or an integer in the smallest unit |
| `UUID` | text |
| `bytes` | base64 text, or better, upload as a file |

Very large integers lose precision in JavaScript (above 2⁵³ − 1), so send big ids as text.

## Pydantic in five ideas

```python
class UserIn(BaseModel):
    email: EmailStr
    password: SecretStr
    age: int | None = None
```

1. **Parse:** `UserIn.model_validate(data)` or `model_validate_json(text)`
2. **Dump:** `user.model_dump()` → dict, `user.model_dump_json()` → text
3. **Convert:** `"42"` becomes `42` when safe. Turn on strict mode to refuse.
4. **Partial update:** `model_dump(exclude_unset=True)` gives only the fields the client really sent. This is how PATCH works.
5. **Read from database objects:** `ConfigDict(from_attributes=True)`

## Use different models for in and out

```python
class UserIn(BaseModel):  email: EmailStr; password: SecretStr
class UserOut(BaseModel): id: int; email: EmailStr
```

If you use one model for everything, two serious bugs appear:

- **Leaking:** the password hash goes out in the response.
- **Mass assignment:** a client sends `"is_admin": true` and it is saved.

## Common mistakes

- `dict()` and `json()` are the old Pydantic v1 names. In v2 use `model_dump()` and `model_dump_json()`. Many old tutorials still show v1.
- Never use `pickle` on data from outside. Loading it can run an attacker's code.

## Example

[`example.py`](example.py): parsing, safe output, and the PATCH trick.

## Exercise

Create `ProductIn` and `ProductOut` with a `Decimal` price and a `created_at` time. Turn one into JSON and back, and check that the price is exactly the same.

Tried it yourself? → [Solution](../../solutions/08_product_models.py)

## Check yourself

1. In a PATCH request, how do you tell "not sent" from "sent as null"?
2. Why must `UserOut` not inherit from a model that contains the password?

<details><summary>Answers</summary>

1. `model_dump(exclude_unset=True)`: a missing key was not sent; a key with `None` was sent as null.
2. It would inherit the password field and could send it to clients.
</details>

**Next:** [09 · Validation](../09-validation/README.md)
