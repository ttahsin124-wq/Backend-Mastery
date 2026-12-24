"""Lesson 22: refresh tokens work once. Using an old one cancels the whole family."""

import hashlib
import secrets
import time
import uuid
from dataclasses import dataclass


@dataclass
class Saved:
    user_id: int
    family: str  # all tokens that come from the same login
    expires: float
    used: bool = False


database: dict[str, Saved] = {}  # hash of the token -> facts. Never the token itself!
cancelled_families: set[str] = set()


class LogInAgain(Exception):
    pass


def hash_token(token: str) -> str:
    # The token is long and random, so a fast hash is fine here (unlike for passwords).
    return hashlib.sha256(token.encode()).hexdigest()


def create(user_id: int, family: str | None = None) -> str:
    token = secrets.token_urlsafe(32)
    thirty_days = 30 * 24 * 3600
    database[hash_token(token)] = Saved(
        user_id, family or uuid.uuid4().hex, time.time() + thirty_days
    )
    return token


def refresh(token: str) -> str:
    saved = database.get(hash_token(token))
    if saved is None or time.time() > saved.expires or saved.family in cancelled_families:
        raise LogInAgain
    if saved.used:
        # Two people have this token: the user and a thief. We can't know who is who.
        cancelled_families.add(saved.family)
        raise LogInAgain
    saved.used = True
    return create(saved.user_id, saved.family)
    # In SQL do this in one step, so two requests can't both win:
    # UPDATE tokens SET used = true WHERE hash = :hash AND used = false


def is_refused(token: str) -> bool:
    try:
        refresh(token)
    except LogInAgain:
        return True
    return False


first = create(user_id=1)
second = refresh(first)  # normal use
third = refresh(second)

phone = create(user_id=1)  # another login of the same user: another family

assert is_refused(first)  # a thief uses the old token ...
assert is_refused(third)  # ... so the newest one stops working too
assert not is_refused(phone)  # the other device is not affected
assert first not in str(database)  # a stolen database contains no usable token
print("rotation and theft detection work")
