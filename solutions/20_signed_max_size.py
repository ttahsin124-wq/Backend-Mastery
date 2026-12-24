"""Lesson 20: the signed URL also fixes the maximum file size."""

import hashlib
import hmac
import time
from urllib.parse import parse_qs, urlencode, urlsplit

SECRET = b"only the backend and the storage know this"


def sign(key: str, expires: int, max_bytes: int) -> str:
    # Everything that must not be changed has to be INSIDE the signed message.
    message = f"PUT\n{key}\n{expires}\n{max_bytes}".encode()
    return hmac.new(SECRET, message, hashlib.sha256).hexdigest()


def create_url(key: str, max_bytes: int) -> str:
    expires = int(time.time()) + 300
    values = {"expires": expires, "max": max_bytes, "signature": sign(key, expires, max_bytes)}
    return f"https://storage.example.com/{key}?{urlencode(values)}"


def storage_accepts(url: str, body: bytes) -> bool:
    parts = urlsplit(url)
    query = {name: values[0] for name, values in parse_qs(parts.query).items()}
    expires, max_bytes = int(query["expires"]), int(query["max"])
    correct = sign(parts.path[1:], expires, max_bytes)
    return (
        hmac.compare_digest(correct, query["signature"])
        and time.time() < expires
        and len(body) <= max_bytes
    )


url = create_url("users/42/photo.jpg", max_bytes=1000)
assert storage_accepts(url, b"x" * 1000)
assert not storage_accepts(url, b"x" * 1001)
assert not storage_accepts(url.replace("max=1000", "max=9999999"), b"x" * 5000)  # cheating
print("too big: refused. Changed limit: refused.")
