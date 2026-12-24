"""Turning JSON into Python objects and back, safely."""

from datetime import UTC, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, SecretStr, ValidationError


class UserIn(BaseModel):
    email: EmailStr
    password: SecretStr  # printed as ******** so it can't leak into logs
    balance: Decimal = Decimal("0")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # may read from any object
    id: int
    email: EmailStr
    balance: Decimal
    created_at: datetime


class UserPatch(BaseModel):
    email: EmailStr | None = None
    nickname: str | None = None


class UserRow:  # pretend this came from the database
    id = 1
    email = "rahim@example.com"
    password_hash = "$argon2id$..."
    balance = Decimal("19.99")
    created_at = datetime(2026, 1, 31, 10, 0, tzinfo=UTC)


# JSON text -> Python object. Note: "19.99" became a Decimal.
user = UserIn.model_validate_json(
    '{"email": "rahim@example.com", "password": "s3cret-pass", "balance": "19.99"}'
)
print(user)
assert "s3cret" not in str(user)

# Database object -> JSON text. The password hash can't escape.
output = UserOut.model_validate(UserRow()).model_dump_json()
print(output)
assert "argon2" not in output
assert UserOut.model_validate_json(output).balance == Decimal("19.99")

# PATCH: only the fields the client really sent
patch = UserPatch.model_validate({"nickname": None})
print("change only:", patch.model_dump(exclude_unset=True))
assert patch.model_dump(exclude_unset=True) == {"nickname": None}

# Bad data gives a precise list of problems
try:
    UserIn.model_validate({"email": "not-an-email"})
except ValidationError as error:
    for problem in error.errors():
        print("problem:", problem["loc"], "-", problem["msg"])
    assert error.error_count() == 2
