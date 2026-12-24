"""Three small defences: safe paths, an SSRF guard and a token bucket."""

import ipaddress
import socket
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit


# ---------- 1. path traversal ----------
def safe_path(folder: Path, user_input: str) -> Path:
    folder = folder.resolve()
    wanted = (folder / user_input).resolve()  # resolve() removes every ".."
    if not wanted.is_relative_to(folder):
        raise PermissionError("outside of the allowed folder")
    return wanted


uploads = Path(tempfile.mkdtemp())
print("ok:     ", safe_path(uploads, "photo.jpg").name)
for attack in ("../../etc/passwd", "/etc/passwd"):
    try:
        safe_path(uploads, attack)
        raise AssertionError("should be refused")
    except PermissionError as error:
        print("refused:", attack, "-", error)


# ---------- 2. SSRF: is this URL safe for OUR server to open? ----------
def is_public_url(url: str) -> bool:
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        return False
    try:
        answers = socket.getaddrinfo(parts.hostname, 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return False
    # Every address behind the name must be public.
    return all(ipaddress.ip_address(answer[4][0]).is_global for answer in answers)
    # Real code must also connect to the SAME address it checked, because the
    # DNS answer can change in between, and must check every redirect again.


for url in (
    "https://127.0.0.1/admin",
    "https://169.254.169.254/",
    "https://10.0.0.5/",
    "file:///etc",
):
    assert not is_public_url(url)
    print("refused:", url)
assert is_public_url("https://8.8.8.8/")


# ---------- 3. token bucket ----------
class TokenBucket:
    """Allows short bursts, but a steady speed over time."""

    def __init__(self, capacity: int, refill_per_second: float) -> None:
        self.capacity = capacity
        self.refill = refill_per_second
        self.tokens = float(capacity)
        self.updated = time.monotonic()  # a clock that never jumps backwards

    def allow(self) -> bool:
        now = time.monotonic()
        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.refill)
        self.updated = now
        if self.tokens < 1:
            return False
        self.tokens -= 1
        return True


bucket = TokenBucket(capacity=3, refill_per_second=10)
burst = [bucket.allow() for _ in range(5)]
time.sleep(0.12)  # enough for one new token
print("burst:", burst, "| after a short wait:", bucket.allow())
assert burst == [True, True, True, False, False]
