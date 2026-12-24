"""What happens when things outside our control go wrong."""

import json
from datetime import timedelta

import anthropic
import httpx2
import pytest
from app.config import Settings
from app.db import Job, now
from app.gateways import GatewayError, HttpSms, MessageWriter
from app.worker import MAX_ATTEMPTS, run_one_job, take_job
from pydantic import ValidationError
from sqlalchemy import select


@pytest.fixture
def job(client, session, log_in, order) -> Job:
    client.post("/v1/certificates", json=order, headers=log_in("teacher@example.com"))
    return session.scalars(select(Job)).one()


def make_due(session, job) -> None:
    job.run_after = now() - timedelta(seconds=1)
    session.commit()


# ---------- worker ----------
def test_a_retry_does_not_send_the_email_twice(session, tools, job):
    tools.sms.failures = 1

    run_one_job(session, tools)
    assert job.status == "waiting"
    assert run_one_job(session, tools) is False  # it waits before trying again

    make_due(session, job)
    run_one_job(session, tools)

    assert job.status == "done"
    assert len(tools.email.sent) == 1
    assert len(tools.sms.sent) == 1


def test_a_hopeless_job_becomes_dead(session, tools, job):
    tools.sms.failures = 100
    for _ in range(MAX_ATTEMPTS):
        make_due(session, job)
        run_one_job(session, tools)

    assert job.status == "dead"
    assert "SMS is down" in job.error
    make_due(session, job)
    assert run_one_job(session, tools) is False


def test_the_job_of_a_dead_worker_is_taken_over(session, tools, job):
    assert take_job(session) is not None  # this worker "crashes" now
    assert take_job(session) is None  # still inside its time limit

    make_due(session, job)
    assert run_one_job(session, tools)
    assert job.status == "done"


def test_a_revoked_certificate_is_never_sent(client, session, tools, log_in, order):
    headers = log_in("teacher@example.com")
    url = client.post("/v1/certificates", json=order, headers=headers).headers["location"]
    client.post(f"{url}/revoke", headers=headers)

    run_one_job(session, tools)

    assert tools.email.sent == tools.sms.sent == []


def test_revoking_while_the_pdf_is_made_wins(client, session, tools, log_in, order):
    headers = log_in("teacher@example.com")
    url = client.post("/v1/certificates", json=order, headers=headers).headers["location"]

    class RevokesMeanwhile:
        def write(self, student, course):
            assert client.post(f"{url}/revoke", headers=headers).status_code == 200
            return "Well done!"

    tools.writer = RevokesMeanwhile()
    run_one_job(session, tools)

    assert client.get(url, headers=headers).json()["status"] == "revoked"
    assert tools.email.sent == []


# ---------- SMS over HTTP ----------
def http_sms(handler) -> HttpSms:
    client = httpx2.Client(transport=httpx2.MockTransport(handler))
    return HttpSms("https://sms.example.com/send", "key", "School", client)


def test_sms_retries_only_when_nothing_was_sent():
    calls = []

    def fails_once(request):
        calls.append(request)
        if len(calls) == 1:
            raise httpx2.ConnectError("no connection", request=request)
        return httpx2.Response(200, json={"id": 77})

    assert http_sms(fails_once).send("+8801712345678", "Hi", key="k1") == "77"
    assert calls[1].headers["idempotency-key"] == "k1"
    assert json.loads(calls[1].content)["text"] == "Hi"


def test_sms_does_not_repeat_after_a_timeout():
    calls = []

    def too_slow(request):
        calls.append(request)
        raise httpx2.ReadTimeout("too slow", request=request)

    with pytest.raises(GatewayError):
        http_sms(too_slow).send("+8801712345678", "Hi", key="k1")
    assert len(calls) == 1  # it may have been sent, so don't send it again at once


# ---------- AI ----------
def writer_with(handler) -> MessageWriter:
    http_client = httpx2.Client(transport=httpx2.MockTransport(handler))
    client = anthropic.Anthropic(api_key="test", http_client=http_client, max_retries=0)
    return MessageWriter(client, "claude-haiku-5-5")


def ai_answer(text: str, stop_reason: str = "end_turn") -> httpx2.Response:
    return httpx2.Response(
        200,
        json={
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-haiku-5-5",
            "content": [{"type": "text", "text": text}],
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 10, "output_tokens": 10},
        },
    )


def test_a_good_ai_sentence_is_used():
    writer = writer_with(lambda _request: ai_answer("Well done, Nadia,\nwhat a journey!"))
    assert writer.write("Nadia", "Backend") == "Well done, Nadia, what a journey!"


@pytest.mark.parametrize(
    "answer",
    [
        httpx2.Response(500, json={"error": {"type": "api_error", "message": "down"}}),
        ai_answer("x" * 1000),  # far too long
        ai_answer("Well done, Nadia, for", stop_reason="max_tokens"),  # cut off
    ],
)
def test_a_bad_ai_answer_uses_the_template(answer):
    writer = writer_with(lambda _request: answer)
    assert writer.write("Nadia", "Backend").startswith("Congratulations, Nadia!")


# ---------- settings ----------
def test_unsafe_settings_stop_the_start(monkeypatch):
    with pytest.raises(ValidationError, match="PostgreSQL"):
        Settings(environment="prod", database_url="sqlite:///x.db", _env_file=None)
    monkeypatch.delenv("CERT_JWT_SECRET")
    with pytest.raises(ValidationError, match="jwt_secret"):
        Settings(_env_file=None)
