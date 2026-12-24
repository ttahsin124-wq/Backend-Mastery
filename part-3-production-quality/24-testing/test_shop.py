"""Fixtures, parametrize, expected errors and a fake SMS sender."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from shop import DELIVERY_FEE, app, delivery_fee, get_sms


# ---------- unit tests ----------
@pytest.mark.parametrize(
    ("subtotal", "expected"),
    [
        (0, DELIVERY_FEE),
        (99_999, DELIVERY_FEE),  # just below the border
        (100_000, 0),  # exactly on the border: bugs love borders
        (100_001, 0),
    ],
)
def test_delivery_is_free_from_1000_taka(subtotal: int, expected: int) -> None:
    assert delivery_fee(subtotal) == expected


def test_negative_subtotal_is_refused() -> None:
    with pytest.raises(ValueError, match="negative"):
        delivery_fee(-1)


# ---------- integration tests ----------
class FakeSms:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send(self, phone: str, text: str) -> None:
        self.sent.append((phone, text))


@pytest.fixture
def sms() -> FakeSms:
    return FakeSms()


@pytest.fixture
def client(sms: FakeSms) -> Iterator[TestClient]:
    app.dependency_overrides[get_sms] = lambda: sms
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()  # cleanup runs even if the test fails


def test_order_adds_delivery_and_sends_one_sms(client: TestClient, sms: FakeSms) -> None:
    response = client.post("/orders", json={"phone": "+8801712345678", "subtotal": 50_000})

    assert response.status_code == 201
    assert response.json() == {"total": 56_000}
    assert sms.sent == [("+8801712345678", "Your order is confirmed. Total: 560.00 taka")]


def test_invalid_order_sends_no_sms(client: TestClient, sms: FakeSms) -> None:
    response = client.post("/orders", json={"phone": "+8801712345678", "subtotal": 0})

    assert response.status_code == 422
    assert sms.sent == []
