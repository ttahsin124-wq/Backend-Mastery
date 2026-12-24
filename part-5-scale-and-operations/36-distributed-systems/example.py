"""Transactional outbox + idempotent consumer: correct even when things crash."""

import json
import sqlite3
import uuid

shop = sqlite3.connect(":memory:")  # database of the order service
shop.executescript("""
CREATE TABLE orders (id INTEGER PRIMARY KEY, amount INTEGER NOT NULL);
CREATE TABLE outbox (id TEXT PRIMARY KEY, type TEXT, payload TEXT, sent INTEGER DEFAULT 0);
""")
delivery = sqlite3.connect(":memory:")  # database of ANOTHER service
delivery.executescript("""
CREATE TABLE inbox (event_id TEXT PRIMARY KEY);
CREATE TABLE parcels (order_id INTEGER);
""")
broker: list[dict] = []  # pretends to be Kafka or RabbitMQ


def create_order(amount: int, crash: bool = False) -> None:
    try:
        with shop:  # ONE transaction for the order and its message
            order_id = shop.execute("INSERT INTO orders (amount) VALUES (?)", (amount,)).lastrowid
            shop.execute(
                "INSERT INTO outbox (id, type, payload) VALUES (?, ?, ?)",
                (str(uuid.uuid4()), "order_created", json.dumps({"order_id": order_id})),
            )
            if crash:
                raise RuntimeError("power failure before commit")
    except RuntimeError as error:
        print("crash:", error)


def relay(crash_before_marking: bool = False) -> None:
    """A small separate program that runs all the time."""
    unsent = shop.execute("SELECT id, type, payload FROM outbox WHERE sent = 0").fetchall()
    for event_id, event_type, payload in unsent:
        broker.append({"id": event_id, "type": event_type, **json.loads(payload)})
        if crash_before_marking:
            print("crash: relay died after publishing, before marking")
            return
        with shop:
            shop.execute("UPDATE outbox SET sent = 1 WHERE id = ?", (event_id,))


def delivery_service() -> None:
    while broker:
        event = broker.pop(0)
        try:
            with delivery:  # remembering and working in the SAME transaction
                delivery.execute("INSERT INTO inbox VALUES (?)", (event["id"],))
                delivery.execute("INSERT INTO parcels VALUES (?)", (event["order_id"],))
            print("delivery: parcel prepared for order", event["order_id"])
        except sqlite3.IntegrityError:
            print("delivery: event seen before, ignored")


create_order(500)
create_order(900, crash=True)  # neither the order nor the message exists
assert shop.execute("SELECT count(*) FROM orders").fetchone()[0] == 1
assert shop.execute("SELECT count(*) FROM outbox").fetchone()[0] == 1

relay(crash_before_marking=True)
relay()  # restarts and publishes the same event again
assert len(broker) == 2

delivery_service()
parcels = delivery.execute("SELECT count(*) FROM parcels").fetchone()[0]
print("orders: 1, messages: 2, parcels:", parcels)
assert parcels == 1

shop.close()
delivery.close()
