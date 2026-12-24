"""SQL from zero, using the SQLite database that comes with Python."""

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")  # SQLite needs this; PostgreSQL always checks
db.executescript("""
CREATE TABLE users (
    id    INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE
);
CREATE TABLE products (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    price INTEGER NOT NULL CHECK (price >= 0)          -- paisa
);
CREATE TABLE orders (
    id      INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id)
);
CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price INTEGER NOT NULL,                       -- price on the day of the sale
    PRIMARY KEY (order_id, product_id)
);
INSERT INTO users VALUES (1,'rahim@x.com'), (2,'karim@x.com'), (3,'nadia@x.com');
INSERT INTO products VALUES (1,'Tea',2000), (2,'Rice',8000), (3,'Oil',18000);
INSERT INTO orders VALUES (1,1), (2,1), (3,2);
INSERT INTO order_items VALUES (1,1,2,2000), (1,2,1,8000), (2,3,1,18000), (3,1,5,1900);
""")


def show(title: str, sql: str, values: tuple = ()) -> list[tuple]:
    rows = db.execute(sql, values).fetchall()
    print(f"\n{title}")
    for row in rows:
        print("  ", row)
    return rows


spent = show(
    "Money spent per user (LEFT JOIN keeps Nadia, who bought nothing)",
    """
    SELECT u.email, COALESCE(SUM(i.quantity * i.unit_price), 0) AS total
    FROM users u
    LEFT JOIN orders o      ON o.user_id = u.id
    LEFT JOIN order_items i ON i.order_id = o.id
    GROUP BY u.id ORDER BY total DESC
    """,
)
assert spent == [("rahim@x.com", 30000), ("karim@x.com", 9500), ("nadia@x.com", 0)]

show(
    "CTE + window function: rank the lines inside every order",
    """
    WITH lines AS (
        SELECT order_id, p.name, quantity * unit_price AS amount
        FROM order_items JOIN products p ON p.id = product_id
    )
    SELECT order_id, name, amount,
           ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY amount DESC) AS place
    FROM lines
    """,
)

print("\nConstraints refuse bad data:")
for sql in [
    "INSERT INTO users VALUES (4,'rahim@x.com')",  # duplicate email
    "INSERT INTO products VALUES (4,'Salt',-5)",  # negative price
    "INSERT INTO orders VALUES (4, 999)",  # user doesn't exist
]:
    try:
        db.execute(sql)
        raise AssertionError("this should have been refused")
    except sqlite3.IntegrityError as error:
        print("  ", error)

evil = "nobody' OR '1'='1"
stolen = db.execute(f"SELECT email FROM users WHERE email = '{evil}'").fetchall()  # noqa: S608
safe = db.execute("SELECT email FROM users WHERE email = ?", (evil,)).fetchall()
print(f"\nSQL injection: unsafe query returned {len(stolen)} users, safe query {len(safe)}")
assert len(stolen) == 3 and safe == []
