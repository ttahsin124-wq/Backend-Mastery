"""Lesson 54: recovery codes for a lost phone."""

import hashlib
import hmac
import secrets

LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # without 0/O and 1/I, which look alike


def clean(code: str) -> str:
    return code.replace("-", "").replace(" ", "").upper()  # people type in many ways


def hash_code(code: str) -> str:
    # 12 characters out of 32 = 60 random bits, so a fast hash is enough here.
    return hashlib.sha256(clean(code).encode()).hexdigest()


def create_codes(count: int = 10) -> tuple[list[str], list[str]]:
    """Returns the codes to SHOW once and the hashes to SAVE."""
    raw = ["".join(secrets.choice(LETTERS) for _ in range(12)) for _ in range(count)]
    shown = ["-".join((code[:4], code[4:8], code[8:])) for code in raw]
    return shown, [hash_code(code) for code in shown]


def use_code(saved: list[str], code: str) -> bool:
    wanted = hash_code(code)
    for item in saved:
        if hmac.compare_digest(item, wanted):
            saved.remove(item)  # works only once
            return True
    return False


shown, saved = create_codes()
print("write these down:", shown[:2], "...")
assert len(set(shown)) == 10
assert use_code(saved, shown[0].lower().replace("-", " "))
assert not use_code(saved, shown[0])
assert not use_code(saved, "AAAA-AAAA-AAAA")
assert len(saved) == 9
assert shown[1] not in str(saved)
# Also: limit the tries, send an email when a code is used, and offer new codes when few are left.
