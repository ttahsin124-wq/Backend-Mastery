"""Lesson 16: the second of two editors is refused."""

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE documents (id INTEGER PRIMARY KEY, body TEXT, version INTEGER)")
db.execute("INSERT INTO documents VALUES (1, 'first text', 1)")


class SomebodyWasFaster(Exception):
    pass


def read(document_id: int) -> tuple[str, int]:
    query = "SELECT body, version FROM documents WHERE id = ?"
    return db.execute(query, (document_id,)).fetchone()


def save(document_id: int, body: str, version_i_read: int) -> None:
    with db:
        result = db.execute(
            """UPDATE documents SET body = ?, version = version + 1
               WHERE id = ? AND version = ?""",
            (body, document_id, version_i_read),
        )
    if result.rowcount == 0:  # nothing matched: the version has changed
        raise SomebodyWasFaster


_, rahims_version = read(1)
_, karims_version = read(1)  # both opened version 1

save(1, "text by Rahim", rahims_version)
try:
    save(1, "text by Karim", karims_version)
    raise AssertionError("Karim must not overwrite Rahim's work")
except SomebodyWasFaster:
    print("Karim is asked to look at the new text first")
assert read(1) == ("text by Rahim", 2)

_, new_version = read(1)  # Karim loads again, combines both texts, saves
save(1, "text by Rahim and Karim", new_version)
assert read(1)[1] == 3
db.close()
# In an HTTP API: send the version as an ETag, require If-Match, and answer 412 if it differs.
