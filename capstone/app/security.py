"""Passwords, tokens and the current user (lesson 22)."""

from datetime import UTC, datetime, timedelta
from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from app.config import get_settings
from app.db import SessionDep, User
from app.errors import NotLoggedIn

ALGORITHM = "HS256"
ISSUER = "certificate-api"
hasher = PasswordHash.recommended()
oauth2 = OAuth2PasswordBearer(tokenUrl="/v1/auth/token")


@lru_cache
def dummy_hash() -> str:
    """Checked when the email doesn't exist, so both cases take equally long."""
    return hasher.hash("nobody uses this password")


def create_token(user_id: int) -> str:
    settings = get_settings()
    current = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "iss": ISSUER,
        "iat": current,
        "exp": current + timedelta(minutes=settings.token_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret.get_secret_value(), algorithm=ALGORITHM)


def current_user(token: Annotated[str, Depends(oauth2)], session: SessionDep) -> User:
    try:
        payload = jwt.decode(
            token,
            get_settings().jwt_secret.get_secret_value(),
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            options={"require": ["exp", "sub", "iss"]},
        )
        user = session.get(User, int(payload["sub"]))
    except (jwt.InvalidTokenError, ValueError) as error:
        raise NotLoggedIn("The token is invalid or has expired") from error
    if user is None:
        raise NotLoggedIn("The token is invalid or has expired")
    return user


CurrentUser = Annotated[User, Depends(current_user)]
