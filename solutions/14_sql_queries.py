"""Lesson 14: three queries on the shop tables."""

import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER);
CREATE TABLE order_items (order_id INTEGER, product_id INTEGER, quantity INTEGER, unit_price INTEGER);
INSERT INTO users VALUES (1,'rahim@x.com'), (2,'karim@x.com'), (3,'nadia@x.com');
INSERT INTO products VALUES (1,'Tea',2000), (2,'Rice',8000), (3,'Oil',18000), (4,'Salt',3000);
INSERT INTO orders VALUES (1,1), (2,1), (3,2);
INSERT INTO order_items VALUES (1,1,2,2000), (1,2,1,8000), (2,3,1,18000), (3,1,5,1900);
""")

# 1. Total sales per product. LEFT JOIN + COALESCE also show Salt, which nobody bought.
sales = db.execute("""
    SELECT p.name, COALESCE(SUM(i.quantity * i.unit_price), 0) AS total
    FROM products p LEFT JOIN order_items i ON i.product_id = p.id
    GROUP BY p.id ORDER BY total DESC, p.name
""").fetchall()
print("sales:", sales)
assert sales == [("Oil", 18000), ("Tea", 13500), ("Rice", 8000), ("Salt", 0)]

# 2. Users who never ordered. NOT EXISTS says exactly what you mean.
never = db.execute("""
    SELECT u.email FROM users u
    WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.user_id = u.id)
""").fetchall()
print("never ordered:", never)
assert never == [("nadia@x.com",)]

# 3. The most expensive product in each order: number the rows, keep number 1.
top = db.execute("""
    WITH numbered AS (
        SELECT i.order_id, p.name, i.unit_price,
               ROW_NUMBER() OVER (PARTITION BY i.order_id ORDER BY i.unit_price DESC) AS place
        FROM order_items i JOIN products p ON p.id = i.product_id
    )
    SELECT order_id, name, unit_price FROM numbered WHERE place = 1 ORDER BY order_id
""").fetchall()
print("most expensive:", top)
assert top == [(1, "Rice", 8000), (2, "Oil", 18000), (3, "Tea", 1900)]
db.close()
