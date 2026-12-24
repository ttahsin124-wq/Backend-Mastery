"""Tests through HTTP, the way a client uses the API."""

from io import BytesIO

import pytest
from app import services
from app.worker import run_one_job
from pypdf import PdfReader


def test_the_whole_story(client, session, tools, log_in, order):
    teacher = log_in("teacher@example.com")

    created = client.post("/v1/certificates", json=order, headers=teacher)
    assert created.status_code == 202
    assert created.json()["status"] == "pending"
    url = created.headers["location"]
    assert client.get(f"{url}/pdf", headers=teacher).status_code == 409  # not ready yet

    assert run_one_job(session, tools)

    assert client.get(url, headers=teacher).json()["status"] == "ready"
    pdf = client.get(f"{url}/pdf", headers=teacher)
    assert pdf.headers["content-type"] == "application/pdf"
    text = PdfReader(BytesIO(pdf.content)).pages[0].extract_text()
    assert "Nadia Rahman" in text
    assert text.count("Dhaka Code School") == 2  # the heading and the watermark

    # Anyone may verify, without logging in and without seeing private data.
    code = created.json()["code"]
    public = client.get(f"/v1/verify/{code}").json()
    assert public["valid"] is True
    assert "nadia@example.com" not in str(public)

    client.post(f"{url}/revoke", headers=teacher)
    assert client.get(f"/v1/verify/{code}").json()["valid"] is False
    assert client.get(f"{url}/pdf", headers=teacher).status_code == 409


def test_nobody_can_touch_a_strangers_certificate(client, log_in, order):
    owner, stranger = log_in("owner@example.com"), log_in("stranger@example.com")
    url = client.post("/v1/certificates", json=order, headers=owner).headers["location"]

    assert client.get(url, headers=stranger).status_code == 404
    assert client.get(f"{url}/pdf", headers=stranger).status_code == 404
    assert client.post(f"{url}/revoke", headers=stranger).status_code == 404
    assert client.get("/v1/certificates", headers=stranger).json()["items"] == []
    assert client.get(url, headers=owner).status_code == 200


def test_a_retry_with_the_same_key_creates_only_one(client, log_in, order):
    headers = log_in("teacher@example.com") | {"Idempotency-Key": "abc"}

    first = client.post("/v1/certificates", json=order, headers=headers).json()
    second = client.post("/v1/certificates", json=order, headers=headers).json()
    different = client.post("/v1/certificates", json=order | {"course": "Cooking"}, headers=headers)

    assert first["id"] == second["id"]
    assert different.status_code == 409
    assert len(client.get("/v1/certificates", headers=headers).json()["items"]) == 1


def test_pages_show_everything_once(client, log_in, order):
    headers = log_in("teacher@example.com")
    for _ in range(5):
        client.post("/v1/certificates", json=order, headers=headers)

    seen, before = [], None
    while True:
        params = {"limit": 2} | ({"before": before} if before else {})
        page = client.get("/v1/certificates", params=params, headers=headers).json()
        seen += [item["id"] for item in page["items"]]
        before = page["next_before"]
        if before is None:
            break

    assert len(seen) == len(set(seen)) == 5
    assert seen == sorted(seen, reverse=True)


@pytest.mark.parametrize(
    "change",
    [
        {"email": "not-an-email"},
        {"student_name": " "},
        {"phone": "01712345678"},  # no country code
        {"status": "ready"},  # a field the client may not set
    ],
)
def test_bad_input_is_refused(client, log_in, order, change):
    headers = log_in("teacher@example.com")
    response = client.post("/v1/certificates", json=order | change, headers=headers)
    assert response.status_code == 422


def test_login_does_not_reveal_which_emails_exist(client, log_in):
    log_in("teacher@example.com")
    wrong = {"username": "teacher@example.com", "password": "wrong"}
    unknown = {"username": "nobody@example.com", "password": "wrong"}

    first, second = (client.post("/v1/auth/token", data=form) for form in (wrong, unknown))

    assert first.status_code == second.status_code == 401
    assert first.json() == second.json()


def test_the_same_email_can_not_register_twice(client, log_in):
    log_in("teacher@example.com")
    again = {
        "email": "TEACHER@example.com",
        "password": "another-long-password",
        "organisation": "Someone else",
    }
    assert client.post("/v1/users", json=again).status_code == 409


@pytest.mark.parametrize("token", ["", "Bearer nonsense", "Bearer a.b.c"])
def test_bad_tokens_are_refused(client, token):
    response = client.get("/v1/users/me", headers={"Authorization": token} if token else {})
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_a_bug_never_leaks_details(client, log_in, monkeypatch):
    headers = log_in("teacher@example.com")

    def broken(*_args):
        raise RuntimeError("secret connection string")

    monkeypatch.setattr(services, "list_certificates", broken)
    response = client.get("/v1/certificates", headers=headers)
    assert response.status_code == 500
    assert "secret" not in response.text


def test_health_and_documentation(client):
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
