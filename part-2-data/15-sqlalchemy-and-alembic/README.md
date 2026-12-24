# 15 · SQLAlchemy and Alembic

> **In one minute:** **SQLAlchemy** lets you work with tables as Python classes. **Alembic** changes your database structure step by step, with every step saved in Git. Learn SQL first: an ORM saves typing, not understanding.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**SQLAlchemy** দিয়ে table কে Python class এর মতো ব্যবহার করা যায়। **Alembic** হলো database এর জন্য Git: গঠনের প্রতিটি বদল ধাপে ধাপে save থাকে।

**N+1 সমস্যা:** ১০০ জনের বাজার আনতে ১০০ বার দোকানে যাওয়া। `selectinload` মানে এক লিস্ট নিয়ে একবারেই সব আনা।

চালু system এ column এর নাম বদলাতে হলে: আগে নতুনটা যোগ করো, data copy করো, তারপর পুরোনোটা বাদ দাও।
</details>

## Three ways to talk to a database

| | Good | Bad |
|---|---|---|
| **Raw SQL** | Full control | You turn rows into objects yourself |
| **Query builder** (SQLAlchemy Core) | Composable, safe | More to learn |
| **ORM** (SQLAlchemy ORM, SQLModel) | Fast to write, typed | Can hide slow queries |

They mix well: ORM for everyday work, SQL for complex reports. **SQLModel** combines SQLAlchemy and Pydantic and is common in FastAPI tutorials; underneath it's still SQLAlchemy.

## The modern style (SQLAlchemy 2)

```python
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    orders: Mapped[list["Order"]] = relationship(back_populates="user")

session.scalars(select(User).where(User.email == email)).one_or_none()
```

If a tutorial says `session.query(User)`, it uses the old style.

## Engine, connection pool, session

- **Engine:** one per process. It owns the **connection pool**, a set of open connections that are reused, because opening one is slow.
- **Session:** one per request. It is your workspace and your transaction. Never share one between requests.

```python
def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
```

PostgreSQL allows 100 connections by default. SQLAlchemy opens up to 15 for each process by default (`pool_size=5` + `max_overflow=10`). With 8 processes that is 8 × 15 = 120, which is too many. Do this arithmetic, or put **PgBouncer** in front.

## The N+1 problem

```python
for user in session.scalars(select(User)):   # 1 query
    print(len(user.orders))                  # + 1 query for EACH user
```

100 users means 101 queries. Fix it by loading together:

```python
select(User).options(selectinload(User.orders))   # 2 queries in total
```

`example.py` counts the queries for you. This is the most common reason ORM apps are slow.

## Migrations with Alembic

Your code changes and the live database must change too, without losing data.

```bash
alembic init migrations
alembic revision --autogenerate -m "add phone to users"   # then READ the file!
alembic upgrade head          # apply
alembic downgrade -1          # go back one step
```

Autogenerate sees a rename as "drop the column and add a new one", which **deletes the data**. Always read the file.

### Changing a live system: expand, then contract

To rename `name` to `full_name` without stopping the service:

1. **Add** `full_name` (nullable)
2. Deploy code that writes both
3. **Copy** old data in small batches
4. Deploy code that reads only `full_name`
5. **Remove** `name`

On big PostgreSQL tables also use `CREATE INDEX CONCURRENTLY`, because a normal `CREATE INDEX` blocks writes.

## Common mistakes

- `Base.metadata.create_all()` in production. It can't change an existing table. Use Alembic.
- Using a lazy relationship with `AsyncSession`. It raises an error; load what you need up front.
- Keeping a transaction open while calling another service.

## Exercise

Add an `Address` table to the example (one user, many addresses). Then list users with addresses in two queries.

Tried it yourself? → [Solution](../../solutions/15_addresses.py)

## Check yourself

1. What is N+1 and how do you fix it?
2. Why is renaming a column in one step dangerous?

<details><summary>Answers</summary>

1. One query for the list plus one per item. Load the related rows together with `selectinload` or a join.
2. During the deployment, old code still runs and looks for the old name.
</details>

**Next:** [16 · Transactions and indexes](../16-transactions-and-indexes/README.md)
