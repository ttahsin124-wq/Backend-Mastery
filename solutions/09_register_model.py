"""Lesson 09: password length, two equal passwords, birth date in the past."""

from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PastDate,
    SecretStr,
    ValidationError,
    model_validator,
)


class RegisterIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    password: SecretStr = Field(min_length=12, max_length=128)
    password_again: SecretStr
    birth_date: PastDate  # Pydantic has a ready-made type for this

    @model_validator(mode="after")  # "after": both fields exist and are already valid
    def passwords_are_equal(self) -> Self:
        if self.password != self.password_again:
            raise ValueError("the passwords are different")
        return self


good = {
    "password": "a-long-password",
    "password_again": "a-long-password",
    "birth_date": "2003-05-17",
}
RegisterIn.model_validate(good)

for change in (
    {"password": "short", "password_again": "short"},
    {"password_again": "something-else"},
    {"birth_date": "2999-01-01"},
):
    try:
        RegisterIn.model_validate(good | change)
        raise AssertionError("should be refused")
    except ValidationError as error:
        print(error.errors()[0]["msg"])
