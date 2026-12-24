# Cheat sheet

[FastAPI](#fastapi) · [Pydantic](#pydantic) · [Settings](#pydantic-settings) · [SQLAlchemy](#sqlalchemy) · [Alembic](#alembic) · [SQL](#sql) · [HTTPX](#httpx) · [pytest](#pytest) · [structlog](#structlog) · [Redis](#redis) · [Git](#git) · [Docker](#docker) · [curl](#curl) · [Status codes](#status-codes) · [Which one?](#which-one-should-i-use)

## FastAPI

```python
from typing import Annotated
from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query

app = FastAPI(title="My API")
router = APIRouter(prefix="/items", tags=["items"])

@router.get("/{item_id}")
def read(item_id: int, q: Annotated[str | None, Query(max_length=50)] = None) -> Item: ...

@router.post("", status_code=201)
def create(item: ItemIn) -> Item: ...                       # a Pydantic model = the body

def get_db():                                               # set up → use → clean up
    with new_session() as session:
        yield session
DbDep = Annotated[Session, Depends(get_db)]

raise HTTPException(404, "Item not found")
app.include_router(router, prefix="/v1")
app.dependency_overrides[get_db] = lambda: fake             # in tests
ClientDep = Annotated[Client, Depends(get_client, scope="lifespan")]   # once per process
```

```bash
fastapi dev app/main.py                 # development   → /docs  /redoc
fastapi run app/main.py --workers 4     # production
uvicorn app.main:app --reload           # the same, started directly
```

## Pydantic

```python
class UserIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=100)
    age: int | None = Field(default=None, ge=0)

    @field_validator("name")
    @classmethod
    def not_admin(cls, value: str) -> str:
        if value == "admin": raise ValueError("reserved")
        return value

UserIn.model_validate(data)             # dict → object
UserIn.model_validate_json(text)        # JSON → object
user.model_dump()                       # object → dict
user.model_dump_json()                  # object → JSON
user.model_dump(exclude_unset=True)     # for PATCH
ConfigDict(from_attributes=True)        # read from database objects
```

## Pydantic Settings

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env")
    database_url: str
    jwt_secret: SecretStr               # .get_secret_value()
```

## SQLAlchemy

```python
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    nickname: Mapped[str | None]

session.get(User, 1)
session.scalars(select(User).where(User.age > 18).order_by(User.id).limit(20)).all()
session.scalar(select(User).where(User.email == email))     # one or None
session.add(user); session.commit(); session.rollback()
select(User).options(selectinload(User.orders))             # fixes N+1
select(Job).with_for_update(skip_locked=True)               # lock a row
```

## Alembic

```bash
alembic revision --autogenerate -m "add phone"     # then READ the file
alembic upgrade head                                # apply everything
alembic downgrade -1                                # one step back
alembic history
```

## SQL

```sql
SELECT u.email, count(o.id) FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE u.active GROUP BY u.email HAVING count(o.id) > 3
ORDER BY 2 DESC LIMIT 10;

INSERT INTO t (a) VALUES (1) ON CONFLICT (a) DO NOTHING RETURNING id;
UPDATE t SET stock = stock - 1 WHERE id = 1 AND stock > 0;
CREATE INDEX CONCURRENTLY ON orders (user_id, created_at DESC);
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;
```

Order in which SQL thinks: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT.

## HTTPX

```python
import httpx2                                    # older projects: import httpx
with httpx2.Client(base_url=url, timeout=httpx2.Timeout(10, connect=3)) as client:
    response = client.post("/sms", json={...}, headers={...})
    response.raise_for_status()
    response.json()
httpx2.Client(transport=httpx2.MockTransport(handler))      # in tests
# errors: httpx2.TransportError (network), httpx2.HTTPStatusError (4xx/5xx)
```

## pytest

```bash
pytest -k name -x --lf -v
pytest --cov=app --cov-branch --cov-report=term-missing
```
```python
@pytest.fixture
def client():
    with TestClient(app) as c: yield c

@pytest.mark.parametrize(("value", "expected"), [(1, 2), (2, 4)])
def test_double(value, expected): assert double(value) == expected

with pytest.raises(ValueError, match="negative"): ...
```

## structlog

```python
log = structlog.get_logger()
log.info("order_created", order_id=1, amount=500)
log.exception("payment_failed", order_id=1)                # inside except
structlog.contextvars.bind_contextvars(request_id=rid)
```

## Redis

```
SET key value EX 60 NX                 (60 seconds, only if it does not exist)
GET key
TTL key
DEL key
INCR counter
HSET user:1 name Rahim
ZADD board 100 rahim
ZRANGE board 0 9 REV WITHSCORES        (top ten)
```

## Git

```bash
git switch -c feature/x
git add -p
git commit -m "Add x"
git push -u origin feature/x
git restore file              # throw away changes
git revert <hash>             # undo a pushed commit
git stash                     # put work aside
git stash pop                 # bring it back
```

## Docker

```bash
docker compose up --build
docker compose logs -f api
docker compose exec api bash
docker compose down           # -v also deletes the data!
```

## curl

```bash
curl -i https://api.example.com/items
curl -X POST localhost:8000/items -H "Content-Type: application/json" -d '{"name":"Tea"}'
curl -H "Authorization: Bearer $TOKEN" localhost:8000/me
```

## Status codes

| | |
|---|---|
| 200 OK · 201 created · 202 accepted, later · 204 no body | worked |
| 301/308 moved for good · 302/307 for now · 304 not changed | look elsewhere |
| 400 bad · 401 who are you? · 403 not allowed · 404 not here | client |
| 409 conflict · 413 too big · 422 invalid · 429 too many | client |
| 500 bug · 502 bad answer behind · 503 not available · 504 too slow behind | server |

## Which one should I use?

| Question | Answer |
|---|---|
| Which database? | PostgreSQL, until you can say why not |
| `def` or `async def`? | `async def` only if everything inside is async |
| PUT or PATCH? | PATCH for some fields, PUT to replace everything |
| Offset or cursor? | Cursor for big or changing lists |
| Session or JWT? | Session for one website; JWT for mobile apps and many services |
| SSE or WebSocket? | SSE if only the server talks |
| Queue or direct call? | Queue if the user needn't wait for the result |
| Monolith or microservices? | Modular monolith first |
| Which password hash? | Argon2id |
| Money? | Integer paisa or `Decimal`, never `float` |
| Time? | UTC in the database, local only on the screen |
