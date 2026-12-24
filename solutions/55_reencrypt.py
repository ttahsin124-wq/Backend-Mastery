"""Lesson 55: change the key of all rows, in small steps that can be interrupted."""

import os
import sqlite3

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEYS = {1: AESGCM.generate_key(256), 2: AESGCM.generate_key(256)}
NEWEST = 2


def encrypt(version: int, row_id: int, text: str) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(KEYS[version]).encrypt(nonce, text.encode(), f"row:{row_id}".encode())


def decrypt(version: int, row_id: int, data: bytes) -> str:
    aad = f"row:{row_id}".encode()
    return AESGCM(KEYS[version]).decrypt(data[:12], data[12:], aad).decode()


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE secrets (id INTEGER PRIMARY KEY, key_version INTEGER, data BLOB)")
for number in range(1, 251):
    db.execute("INSERT INTO secrets VALUES (?, 1, ?)", (number, encrypt(1, number, f"s{number}")))
db.commit()


def reencrypt_batch(size: int = 100) -> int:
    # The WHERE clause IS the memory: finished rows are never selected again.
    rows = db.execute(
        "SELECT id, key_version, data FROM secrets WHERE key_version < ? LIMIT ?", (NEWEST, size)
    ).fetchall()
    with db:  # one short transaction for each batch
        for row_id, version, data in rows:
            fresh = encrypt(NEWEST, row_id, decrypt(version, row_id, data))
            db.execute(
                # "AND data = ?": if a user changed the row meanwhile, leave it alone
                "UPDATE secrets SET key_version = ?, data = ? WHERE id = ? AND data = ?",
                (NEWEST, fresh, row_id, data),
            )
    return len(rows)


reencrypt_batch()  # ... and now the server restarts
left = db.execute("SELECT count(*) FROM secrets WHERE key_version = 1").fetchone()[0]
print("left after the interruption:", left)
assert left == 150
while reencrypt_batch():
    pass
del KEYS[1]  # only now is the old key not needed (keep it while old backups need it)
rows = db.execute("SELECT id, key_version, data FROM secrets").fetchall()
assert all(decrypt(version, row_id, data) == f"s{row_id}" for row_id, version, data in rows)
print("all", len(rows), "rows use the new key")
db.close()
