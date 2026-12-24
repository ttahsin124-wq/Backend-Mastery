"""UUIDv7, soft delete, an audit log and a tree."""

import secrets
import sqlite3
import time
import uuid


def uuid7(milliseconds: int | None = None) -> uuid.UUID:
    """48 bits of time + 74 random bits. From Python 3.14: uuid.uuid7()."""
    moment = time.time_ns() // 1_000_000 if milliseconds is None else milliseconds
    value = moment << 80 | secrets.randbits(80)
    value = value & ~(0xF << 76) | 0x7 << 76  # version 7
    value = value & ~(0x3 << 62) | 0x2 << 62  # variant
    return uuid.UUID(int=value)


ids = [uuid7(1_790_000_000_000 + second * 1000) for second in range(5)]
print("sorted by time:", [str(item)[:13] for item in ids[:3]])
assert ids == sorted(ids) and ids[0].version == 7
random_ids = [uuid.uuid4() for _ in range(20)]
assert random_ids != sorted(random_ids)

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL, deleted_at TEXT);
-- unique only among the living
CREATE UNIQUE INDEX one_active_email ON users (email) WHERE deleted_at IS NULL;

CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER, field TEXT, old TEXT, new TEXT
);
CREATE TRIGGER remember_email AFTER UPDATE OF email ON users WHEN old.email <> new.email
BEGIN
    INSERT INTO audit_log (user_id, field, old, new) VALUES (old.id, 'email', old.email, new.email);
END;
CREATE TRIGGER audit_is_forever BEFORE DELETE ON audit_log
BEGIN SELECT RAISE(ABORT, 'the audit log can not be deleted'); END;

CREATE TABLE categories (id INTEGER PRIMARY KEY, name TEXT, parent_id INTEGER);
INSERT INTO categories VALUES (1,'Food',NULL), (2,'Drinks',1), (3,'Tea',2), (4,'Clothes',NULL);
""")

# ---------- soft delete ----------
db.execute("INSERT INTO users (email) VALUES ('rahim@x.com')")
db.execute("UPDATE users SET deleted_at = CURRENT_TIMESTAMP WHERE id = 1")
db.execute("INSERT INTO users (email) VALUES ('rahim@x.com')")  # may register again
try:
    db.execute("INSERT INTO users (email) VALUES ('rahim@x.com')")
    raise AssertionError("two active accounts!")
except sqlite3.IntegrityError as error:
    print("soft delete + partial index:", error)

# ---------- audit log ----------
db.execute("UPDATE users SET email = 'new@x.com' WHERE id = 2")
print("audit:", db.execute("SELECT user_id, field, old, new FROM audit_log").fetchall())
try:
    db.execute("DELETE FROM audit_log")
    raise AssertionError("history was destroyed!")
except sqlite3.IntegrityError as error:
    print("refused:", error)

# ---------- a tree: everything below "Food" ----------
tree = db.execute("""
    WITH RECURSIVE below(id, name, depth) AS (
        SELECT id, name, 0 FROM categories WHERE name = 'Food'
        UNION ALL
        SELECT c.id, c.name, depth + 1 FROM categories c JOIN below b ON c.parent_id = b.id
    )
    SELECT name, depth FROM below
""").fetchall()
print("tree:", tree)
assert tree == [("Food", 0), ("Drinks", 1), ("Tea", 2)]
db.close()
