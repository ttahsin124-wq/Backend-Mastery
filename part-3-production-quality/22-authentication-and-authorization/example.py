"""Passwords, JWT, roles, and the ownership check that people forget."""

import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.testclient import TestClient
from pwdlib import PasswordHash
from pydantic import BaseModel

SECRET = secrets.token_hex(32)  # in a real app: from settings
ALGORITHM = "HS256"
hasher = PasswordHash.recommended()  # Argon2


class User(BaseModel):
    id: int
    email: str
    role: str
    password_hash: str


USERS = {
    1: User(id=1, email="rahim@x.com", role="user", password_hash=hasher.hash("rahim-password")),
    2: User(id=2, email="boss@x.com", role="admin", password_hash=hasher.hash("admin-password")),
}
INVOICES = {7: {"id": 7, "owner_id": 1}, 8: {"id": 8, "owner_id": 2}}
DUMMY_HASH = hasher.hash("nobody has this password")

app = FastAPI()
oauth2 = OAuth2PasswordBearer(tokenUrl="login")  # adds the "Authorize" button in /docs


def create_token(user_id: int, minutes: int = 15) -> str:
    now = datetime.now(UTC)
    payload = {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=minutes)}
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


@app.post("/login")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = next((user for user in USERS.values() if user.email == form.username), None)
    # Always do the slow check, so timing doesn't reveal which emails exist.
    correct = hasher.verify(form.password, user.password_hash if user else DUMMY_HASH)
    if not user or not correct:
        raise HTTPException(401, "Wrong email or password")  # one message for both
    return {"access_token": create_token(user.id), "token_type": "bearer"}


def current_user(token: Annotated[str, Depends(oauth2)]) -> User:
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
        return USERS[int(payload["sub"])]
    except (jwt.InvalidTokenError, KeyError, ValueError) as error:
        raise HTTPException(
            401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"}
        ) from error


CurrentUser = Annotated[User, Depends(current_user)]


def admin_only(user: CurrentUser) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Admins only")
    return user


@app.get("/invoices/{invoice_id}")
def read_invoice(invoice_id: int, user: CurrentUser):
    invoice = INVOICES.get(invoice_id)
    # Someone else's invoice looks exactly like one that doesn't exist.
    if not invoice or (invoice["owner_id"] != user.id and user.role != "admin"):
        raise HTTPException(404, "Invoice not found")
    return invoice


@app.get("/admin/report", dependencies=[Depends(admin_only)])
def report():
    return {"users": len(USERS)}


client = TestClient(app)


def get(path: str, token: str) -> int:
    return client.get(path, headers={"Authorization": f"Bearer {token}"}).status_code


def log_in(email: str, password: str):
    return client.post("/login", data={"username": email, "password": password})


rahim = log_in("rahim@x.com", "rahim-password").json()["access_token"]
boss = log_in("boss@x.com", "admin-password").json()["access_token"]
forged = jwt.encode({"sub": "2"}, "a-key-guessed-by-an-attacker-0123456789", algorithm=ALGORITHM)

checks = {
    "wrong password": (log_in("rahim@x.com", "guess").status_code, 401),
    "own invoice": (get("/invoices/7", rahim), 200),
    "someone else's invoice": (get("/invoices/8", rahim), 404),
    "normal user opens admin page": (get("/admin/report", rahim), 403),
    "admin opens admin page": (get("/admin/report", boss), 200),
    "expired token": (get("/invoices/7", create_token(1, minutes=-1)), 401),
    "forged token": (get("/invoices/8", forged), 401),
}
for name, (got, expected) in checks.items():
    print(f"{got}  {name}")
    assert got == expected, name
