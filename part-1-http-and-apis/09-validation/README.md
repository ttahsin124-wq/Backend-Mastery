# 09 · Validation and transformation

> **In one minute:** Never trust input. Check it at the entrance, clean it, and let only good data go deeper. Then the rest of your code can stay simple.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Validation হলো দরজার নিরাপত্তারক্ষী: খারাপ data ভেতরে ঢুকতেই পারবে না। তাহলে ভেতরের code সহজ থাকে।

চারটা প্রশ্ন করো: ধরন ঠিক? গঠন ঠিক? অর্থ আছে (শেষের তারিখ শুরুর পরে)? এখন অনুমতি আছে (email আগে নেওয়া হয়নি)?

শেষ প্রশ্নটার জন্য database লাগে। দুজন একই মুহূর্তে একই email দিলে code এর check দুজনকেই "খালি আছে" বলতে পারে। তাই আসল পাহারাদার হলো database এর **UNIQUE** নিয়ম।
</details>

🎥 Video 9

## Four levels of checking

| Level | Question | Example | Where |
|---|---|---|---|
| **Type** | Is it the right kind? | `age` is a number | Pydantic type |
| **Syntax** | Does it have the right form? | looks like an email | `Field`, `pattern` |
| **Meaning** | Does it make sense? | end date after start date | Pydantic validator |
| **Business rule** | Is it allowed *now*? | the email isn't taken; stock is enough | service layer + database |

The first three need only the request itself. The fourth needs the database, so it doesn't belong in a Pydantic model.

## The tools

```python
class EventIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=3, max_length=100)
    seats: int = Field(gt=0, le=10_000)
    starts_at: AwareDatetime
    ends_at: AwareDatetime

    @field_validator("title")          # one field
    @model_validator(mode="after")     # several fields together
```

- `extra="forbid"` rejects unknown fields, so typos and attacks are noticed.
- **Reusable types:** `Phone = Annotated[str, AfterValidator(clean_phone)]`. Write the rule once, use it everywhere.

## Transformation

Clean while you validate: trim spaces, lowercase an email, turn `017...` into `+88017...`. Always do this *before* checking for duplicates, otherwise `Rahim@x.com` and `rahim@x.com` become two accounts.

## The race you must know about

```python
if not email_exists(email):   # request A and request B both see "free"
    create_user(email)        # both create it
```

Two requests can pass the check at the same moment. Only a **UNIQUE constraint in the database** is a real guarantee. Do the check for a friendly message, keep the constraint for the truth, and turn the constraint error into `409 Conflict`.

## Good error messages

Say which field, what is wrong, and what is expected, and return **all** problems at once. FastAPI does this for you with status 422.

## Common mistakes

- No upper limits. `max_length` and a maximum page size also protect you from attacks. For the whole request, use `FastAPI(max_body_size=...)`.
- Overly clever patterns. For email, check the form, then send a confirmation link. That is the only real proof.
- Trusting an uploaded file's name or extension (lesson 20).

## Example

[`example.py`](example.py): cleaning a phone number, comparing two fields, forbidding extra fields.

## Exercise

Write a `RegisterIn` model: password at least 12 characters, `password` equals `password_again`, birth date in the past.

Tried it yourself? → [Solution](../../solutions/09_register_model.py)

## Check yourself

1. Where do you check "this username is free", and what makes it truly safe?
2. Why forbid extra fields?

<details><summary>Answers</summary>

1. In the service layer for a friendly message, and with a UNIQUE constraint in the database for safety.
2. It catches typos and stops clients from quietly sending fields such as `is_admin`.
</details>

**Next:** [10 · REST API design](../10-rest-api-design/README.md)
