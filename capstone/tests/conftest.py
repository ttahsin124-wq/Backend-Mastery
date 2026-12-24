"""Fixtures shared by all tests (lesson 24)."""

import os
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

# Must be set before the app is imported.
os.environ["CERT_ENVIRONMENT"] = "test"
os.environ["CERT_JWT_SECRET"] = "only-for-tests-0123456789-0123456789"
os.environ["CERT_SMS_PROVIDER"] = "console"
os.environ["CERT_SMTP_HOST"] = os.environ["CERT_AI_API_KEY"] = ""

from app.config import get_settings  # noqa: E402
from app.db import Base, get_engine, new_session  # noqa: E402
from app.gateways import GatewayError, MessageWriter  # noqa: E402
from app.main import app  # noqa: E402
from app.worker import Tools  # noqa: E402


class FakeSms:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []
        self.failures = 0

    def send(self, to: str, text: str, key: str) -> str:
        if self.failures:
            self.failures -= 1
            raise GatewayError("SMS is down")
        self.sent.append((to, text))
        return "sms-1"


class FakeEmail:
    def __init__(self) -> None:
        self.sent: list[tuple[str, bytes]] = []

    def send(self, to: str, subject: str, text: str, pdf: bytes) -> str:
        self.sent.append((to, pdf))
        return "email-1"


@pytest.fixture(autouse=True)
def fresh_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Every test starts with empty tables and an empty storage folder."""
    # Set CERT_TEST_DATABASE_URL to run the same tests on PostgreSQL.
    url = os.environ.get("CERT_TEST_DATABASE_URL", f"sqlite:///{tmp_path}/test.db")
    monkeypatch.setenv("CERT_DATABASE_URL", url)
    monkeypatch.setenv("CERT_STORAGE_DIR", str(tmp_path / "storage"))
    get_settings.cache_clear()
    get_engine.cache_clear()
    engine = get_engine()
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    engine.dispose()


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def session() -> Iterator[Session]:
    with new_session() as database_session:
        yield database_session


@pytest.fixture
def tools() -> Tools:
    return Tools(
        sms=FakeSms(),
        email=FakeEmail(),
        writer=MessageWriter(client=None, model=""),
        storage=get_settings().storage_dir,
        public_url="https://certificates.example.com",
    )


@pytest.fixture
def log_in(client: TestClient) -> Callable[[str], dict[str, str]]:
    """Registers a user and returns the headers for their requests."""

    def register_and_log_in(email: str) -> dict[str, str]:
        password = "a-long-test-password"
        user = {"email": email, "password": password, "organisation": "Dhaka Code School"}
        assert client.post("/v1/users", json=user).status_code == 201
        form = {"username": email, "password": password}
        token = client.post("/v1/auth/token", data=form).json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return register_and_log_in


@pytest.fixture
def order() -> dict[str, str]:
    return {
        "student_name": "Nadia Rahman",
        "course": "Backend Mastery",
        "email": "nadia@example.com",
        "phone": "+8801712345678",
    }
