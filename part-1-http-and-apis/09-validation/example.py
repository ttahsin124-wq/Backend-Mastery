"""Check and clean input at the entrance."""

import re
from typing import Annotated, Self

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


def clean_bd_phone(value: str) -> str:
    """Accept 017..., 88017... or +88017... and always store +88017..."""
    digits = re.sub(r"[\s-]", "", value).removeprefix("+").removeprefix("88")
    if not re.fullmatch(r"01[3-9]\d{8}", digits):
        raise ValueError("must be a Bangladeshi mobile number, like 01712345678")
    return "+88" + digits


Phone = Annotated[str, AfterValidator(clean_bd_phone)]  # reuse this type anywhere


class EventIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=3, max_length=100)
    seats: int = Field(gt=0, le=10_000)
    contact: Phone
    starts_at: AwareDatetime  # refuses a time without a timezone
    ends_at: AwareDatetime

    @field_validator("title")
    @classmethod
    def one_space_between_words(cls, value: str) -> str:
        return " ".join(value.split())

    @model_validator(mode="after")
    def end_after_start(self) -> Self:
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be after starts_at")
        return self


app = FastAPI()


@app.post("/events", status_code=201)
def create_event(event: EventIn) -> EventIn:
    return event


client = TestClient(app)
good = {
    "title": "  Python    meetup ",
    "seats": 50,
    "contact": "01712-345678",
    "starts_at": "2026-03-01T10:00:00+06:00",
    "ends_at": "2026-03-01T12:00:00+06:00",
}
response = client.post("/events", json=good)
print(response.status_code, response.json()["title"], response.json()["contact"])
assert response.json()["contact"] == "+8801712345678"
assert response.json()["title"] == "Python meetup"

bad = good | {"seats": 0, "contact": "12345", "is_admin": True}
response = client.post("/events", json=bad)
print(response.status_code)
for problem in response.json()["detail"]:
    print("  ", problem["loc"][-1], "->", problem["msg"])
assert len(response.json()["detail"]) == 3  # every problem, not only the first

assert client.post("/events", json=good | {"ends_at": good["starts_at"]}).status_code == 422
