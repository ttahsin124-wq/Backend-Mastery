"""What clients send and receive (lessons 08 and 09)."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

LowerEmail = Annotated[EmailStr, AfterValidator(str.lower)]
Phone = Annotated[str, Field(pattern=r"^\+[1-9]\d{7,14}$", examples=["+8801712345678"])]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class UserIn(Input):
    email: LowerEmail
    password: str = Field(min_length=12, max_length=128)
    organisation: str = Field(min_length=2, max_length=100)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    organisation: str


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"  # noqa: S105


class CertificateIn(Input):
    student_name: str = Field(min_length=2, max_length=100, examples=["Nadia Rahman"])
    course: str = Field(min_length=2, max_length=150, examples=["Backend Mastery"])
    email: LowerEmail
    phone: Phone | None = None


class CertificateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    student_name: str
    course: str
    email: str
    phone: str | None
    message: str | None
    status: Literal["pending", "ready", "revoked"]
    created_at: datetime


class CertificatePage(BaseModel):
    items: list[CertificateOut]
    next_before: int | None = Field(description="Send this as `before` to get the next page")


class Verification(BaseModel):
    """Public, so it contains no email and no phone number."""

    valid: bool
    student_name: str
    course: str
    organisation: str
    issued_at: datetime


class Problem(BaseModel):
    type: str
    title: str
    status: int
    detail: str
