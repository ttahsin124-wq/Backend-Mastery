# 21 · Configuration and Pydantic Settings

> **In one minute:** The same code runs on your laptop, in testing and in production. Everything that differs (addresses, passwords, switches) comes from **outside** the code. **Pydantic Settings** reads it, checks it, and refuses to start if something is missing.

<details><summary><b>বাংলায় সহজ করে</b></summary>

একই code তোমার laptop এ, test এ আর আসল server এ চলে। যা বদলায় (database এর ঠিকানা, password) তা code এর **বাইরে** থাকে।

**Pydantic Settings** শুরুতেই সব পরীক্ষা করে। কিছু বাদ থাকলে app চালুই হবে না। রাত ৩টায় customer এর সামনে ভাঙার চেয়ে এটা অনেক ভালো।

`.env` ফাইল কখনো Git এ দেবে না। তার বদলে শুধু নামগুলো দিয়ে `.env.example` দাও।
</details>

🎥 Video 17

## What is configuration?

A simple test: *could you make the repository public right now without exposing a password?*

| Kind | Example | Where |
|---|---|---|
| Settings | log level, page size | environment variables |
| **Secrets** | database password, API keys | a secret manager → environment |
| Feature flags | `NEW_CHECKOUT=true` | environment, or a flag service |
| Business rules | "minimum order 100 taka" | code or database, **not** configuration |

## Pydantic Settings

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_")

    environment: Literal["dev", "test", "prod"] = "dev"
    database_url: str                 # no default → required
    jwt_secret: SecretStr             # hidden when printed
    page_size: int = 20               # "20" from the environment becomes 20
```

**Who wins?** Values given in code → environment variables → `.env` file → defaults.

Read settings once, and check them **at startup**:

```python
@lru_cache
def get_settings() -> Settings:
    return Settings()
```

A missing password should stop the deployment in the first second, not cause an error for a customer at 3 a.m.

## `.env` rules

- `.env` is for **your laptop only**, and it's in `.gitignore`.
- Commit an `.env.example` with every name and no real values. New teammates will thank you.
- In production, the platform or a secret manager (AWS Secrets Manager, Vault, Kubernetes Secrets) sets the values.

## Secrets need a life plan

- Different secrets for each environment
- **Rotation:** can you change the key today without downtime? Accept the old and the new key together for a short time.
- Give each key only the permissions it needs
- Never print settings in logs. `SecretStr` helps, because it shows `**********`.

## Common mistakes

- `os.getenv("DEBUG")` returns **text**, and the text `"False"` counts as true in Python. Pydantic converts it properly.
- `if environment == "prod":` spread through the code. Use named switches such as `send_real_sms`.
- A dangerous default like `jwt_secret: str = "secret"`. Someone will run it in production.

## Example

[`example.py`](example.py): text converted to types, a missing value, a bad value, and a rule that only applies in production.

## Exercise

Add `allowed_origins: list[str]` and set it from the environment as JSON: `APP_ALLOWED_ORIGINS='["https://a.com"]'`.

Tried it yourself? → [Solution](../../solutions/21_allowed_origins.py)

## Check yourself

1. Why is failing at startup better than using a default password?
2. Your teammate says "`.env` was committed, but I deleted it in the next commit". Is that fine?

<details><summary>Answers</summary>

1. You notice at once. With a default, you may be running insecurely for months.
2. No. It's still in the Git history. Change every secret that was in it.
</details>

**Next:** [22 · Authentication and authorization](../22-authentication-and-authorization/README.md)
