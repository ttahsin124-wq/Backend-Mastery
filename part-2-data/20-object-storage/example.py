"""How presigned URLs work, and how to check a file's real type."""

import hashlib
import hmac
import time
import uuid
from urllib.parse import parse_qs, urlencode, urlsplit

SECRET = b"only the backend and the storage know this"


def sign(method: str, key: str, expires: int) -> str:
    message = f"{method}\n{key}\n{expires}".encode()
    return hmac.new(SECRET, message, hashlib.sha256).hexdigest()


def create_upload_url(key: str, valid_seconds: int = 300) -> str:
    expires = int(time.time()) + valid_seconds
    query = urlencode({"expires": expires, "signature": sign("PUT", key, expires)})
    return f"https://storage.example.com/{key}?{query}"


def storage_accepts(method: str, url: str) -> bool:
    """What the storage server checks when the client arrives."""
    parts = urlsplit(url)
    query = parse_qs(parts.query)
    key, expires = parts.path.removeprefix("/"), int(query["expires"][0])
    good_signature = hmac.compare_digest(query["signature"][0], sign(method, key, expires))
    return good_signature and time.time() < expires


key = f"users/42/{uuid.uuid4()}.jpg"  # WE choose the name, never the user
url = create_upload_url(key)
print(url[:110], "...")

assert storage_accepts("PUT", url)
assert not storage_accepts("DELETE", url)  # another action
assert not storage_accepts("PUT", url.replace("users/42", "users/1"))  # another user's folder
assert not storage_accepts("PUT", create_upload_url(key, valid_seconds=-1))  # too late
print("changed method, changed key and expired URL: all refused")

MAGIC_BYTES = {
    b"\x89PNG\r\n\x1a\n": "image/png",
    b"\xff\xd8\xff": "image/jpeg",
    b"%PDF-": "application/pdf",
}


def real_type(content: bytes) -> str | None:
    for start, media_type in MAGIC_BYTES.items():
        if content.startswith(start):
            return media_type
    return None


assert real_type(b"\x89PNG\r\n\x1a\n....") == "image/png"
assert real_type(b"<script>steal()</script>") is None  # even if it is called photo.png
print("a script called photo.png was recognised and refused")
