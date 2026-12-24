# 14 · SQL and PostgreSQL

> **In one minute:** A relational database keeps data in tables, connects the tables with keys, and refuses data that breaks your rules. SQL is how you talk to it. This is the most valuable skill in backend work, so give it the most time.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Database এ data থাকে table এ, আর **foreign key** দিয়ে table গুলো জোড়া থাকে। প্রতিটি তথ্য **একবারই** রাখবে, নাহলে এক জায়গায় বদলে অন্য জায়গায় ভুলে যাবে।

`JOIN` শুধু মিল থাকা সারি দেয়। `LEFT JOIN` বাম দিকের সবাইকে রাখে, মিল না থাকলেও। যেমন যে কিছু কেনেনি তাকেও তালিকায় দেখতে চাইলে `LEFT JOIN`।

**SQL injection** ঠেকাতে value কখনো string এ জোড়া দেবে না, সবসময় parameter হিসেবে পাঠাবে। এই lesson এ সবচেয়ে বেশি সময় দাও।
</details>

🎥 Video 12

## Why not just a file?

A database gives you things that are very hard to build yourself: many users writing at once, no half-finished changes after a crash, fast search in millions of rows, and rules that no buggy code can bypass.

**Why PostgreSQL?** Free, strict, reliable, and able to do JSON, full-text search and geographic data. It's a safe default for almost any project.

## Tables and relationships

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : "appears in"
    USERS { bigint id PK
            text email UK }
    ORDERS { bigint id PK
             bigint user_id FK
             text status }
    ORDER_ITEMS { bigint order_id FK
                  bigint product_id FK
                  int quantity
                  int unit_price }
```

| Relationship | How |
|---|---|
| One to many | Foreign key on the "many" side: `orders.user_id` |
| Many to many | A table in the middle: `order_items` |
| One to one | Foreign key that is also UNIQUE |

## Let the database protect you

```sql
CREATE TABLE products (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       TEXT        NOT NULL,
    price      INTEGER     NOT NULL CHECK (price >= 0),   -- paisa
    sku        TEXT        NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

`NOT NULL`, `UNIQUE`, `CHECK` and `REFERENCES` are your last line of defence. Application code has bugs; constraints hold anyway.

**PostgreSQL types to prefer:** `TEXT`, `BIGINT`, `NUMERIC` or integer paisa for money, `TIMESTAMPTZ` for time, `UUID`, `JSONB` for data that is truly flexible.

## The queries you need every day

```sql
SELECT name, price FROM products
WHERE price < 10000 AND name ILIKE '%tea%'
ORDER BY price DESC LIMIT 20;

-- join: put related rows side by side
SELECT u.email, o.id FROM orders o JOIN users u ON u.id = o.user_id;

-- LEFT JOIN: also keep users who have no orders
SELECT u.email, count(o.id) AS orders
FROM users u LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.email HAVING count(o.id) < 3;   -- customers with fewer than 3 orders

INSERT INTO products (name, price, sku) VALUES ('Tea', 2050, 'T1') RETURNING id;
UPDATE products SET price = 2100 WHERE id = 7;   -- forget WHERE = change every row!
DELETE FROM products WHERE id = 7;
```

`WHERE` filters rows before grouping. `HAVING` filters groups after. **Window functions** (`row_number() OVER (...)`) and **CTEs** (`WITH ... AS`) come next; both are in the example.

## Normalization in one sentence

Store each fact **once**. If a customer's address is in 500 order rows, changing it means 500 updates, and one will be missed.

Sometimes you copy on purpose. `order_items.unit_price` keeps the price *at the time of sale*, because it's a different fact from today's price.

## SQL injection

```python
db.execute(f"SELECT * FROM users WHERE email = '{email}'")      # ❌ attacker writes SQL
db.execute("SELECT * FROM users WHERE email = ?", (email,))     # ✅ value stays a value
```

**Always** pass values as parameters. `example.py` shows the attack working and then failing.

## Practise for real

[`example.py`](example.py) uses SQLite, which is built into Python, so you can start now. Then install PostgreSQL (or `docker compose up` from lesson 38) and use `psql`:

```
\l  databases     \dt  tables     \d products  columns     \x  wide rows     \q  quit
```

## Exercise

On the example's tables, write queries for: total sales per product; users who never ordered; the most expensive product in each order.

Tried it yourself? → [Solution](../../solutions/14_sql_queries.py)

## Check yourself

1. Difference between `JOIN` and `LEFT JOIN`?
2. Why store `unit_price` in `order_items` when `products` already has a price?

<details><summary>Answers</summary>

1. `JOIN` keeps only rows that match on both sides. `LEFT JOIN` keeps every left row, with NULLs where nothing matches.
2. The product's price changes later, but the old order must not.
</details>

**Next:** [15 · SQLAlchemy and Alembic](../15-sqlalchemy-and-alembic/README.md)
