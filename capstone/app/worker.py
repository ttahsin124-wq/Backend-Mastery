"""The background worker (lesson 29). Start it with:  python -m app.worker"""

import signal
import threading
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path

import structlog
from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import Certificate, Job, Notification, User, new_session, now
from app.gateways import (
    EmailSender,
    MessageWriter,
    SmsSender,
    create_email,
    create_sms,
    create_writer,
)
from app.logs import configure_logs
from app.pdf import add_watermark, draw_certificate

log = structlog.get_logger()
MAX_ATTEMPTS = 5
JOB_TIME_LIMIT = timedelta(minutes=5)


@dataclass
class Tools:
    """What a job needs. Tests put fakes in here."""

    sms: SmsSender
    email: EmailSender
    writer: MessageWriter
    storage: Path
    public_url: str


def create_tools() -> Tools:
    settings = get_settings()
    return Tools(
        sms=create_sms(settings),
        email=create_email(settings),
        writer=create_writer(settings),
        storage=settings.storage_dir,
        public_url=settings.public_url,
    )


def pdf_path(storage: Path, code: str) -> Path:
    return storage / f"{code}.pdf"  # the code is made by us, never by a user


def _was_sent(session: Session, certificate_id: int, channel: str) -> bool:
    return session.get(Notification, (certificate_id, channel)) is not None


def issue_certificate(session: Session, tools: Tools, certificate_id: int) -> None:
    """Every step can be repeated safely, because this job may run more than once."""
    certificate = session.get_one(Certificate, certificate_id)
    if certificate.status == "revoked":
        return
    owner = session.get_one(User, certificate.owner_id)
    url = f"{tools.public_url}/v1/verify/{certificate.code}"

    if certificate.message is None:
        certificate.message = tools.writer.write(certificate.student_name, certificate.course)
        session.commit()  # a repeated job doesn't pay for the AI again

    path = pdf_path(tools.storage, certificate.code)
    if certificate.status == "pending":
        pdf = draw_certificate(
            student=certificate.student_name,
            course=certificate.course,
            organisation=owner.organisation,
            message=certificate.message,
            issued=certificate.created_at,
            verify_url=url,
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        unfinished = path.with_suffix(".tmp")
        unfinished.write_bytes(add_watermark(pdf, owner.organisation))
        unfinished.replace(path)  # nobody can ever see half a file
        # Only pending -> ready. The owner may have revoked it while we were drawing.
        change = update(Certificate).where(
            Certificate.id == certificate_id, Certificate.status == "pending"
        )
        session.execute(change.values(status="ready"))
        session.commit()
        session.refresh(certificate)
        if certificate.status != "ready":
            return

    if not _was_sent(session, certificate.id, "email"):
        text = f"{certificate.message}\n\nAnyone can check your certificate here:\n{url}"
        subject = f"Your certificate: {certificate.course}"
        sent = tools.email.send(certificate.email, subject, text, path.read_bytes())
        session.add(Notification(certificate_id=certificate.id, channel="email", provider_id=sent))
        session.commit()

    if certificate.phone and not _was_sent(session, certificate.id, "sms"):
        text = f"Your certificate is ready: {url}"
        sent = tools.sms.send(certificate.phone, text, key=f"certificate-{certificate.code}")
        session.add(Notification(certificate_id=certificate.id, channel="sms", provider_id=sent))
        session.commit()


def take_job(session: Session) -> Job | None:
    query = (
        select(Job)
        # A "running" job past its time belongs to a worker that died: take it over.
        .where(or_(Job.status == "waiting", Job.status == "running"), Job.run_after <= now())
        .order_by(Job.run_after, Job.id)
        .limit(1)
        .with_for_update(skip_locked=True)  # two workers never take the same job
    )
    job = session.scalar(query)
    if job is not None:
        job.status = "running"
        job.attempts += 1
        job.run_after = now() + JOB_TIME_LIMIT
    session.commit()
    return job


def run_one_job(session: Session, tools: Tools) -> bool:
    job = take_job(session)
    if job is None:
        return False
    job_id, attempts = job.id, job.attempts
    structlog.contextvars.bind_contextvars(job_id=job_id, attempt=attempts)
    try:
        if job.name != "issue_certificate":
            raise ValueError(f"unknown job {job.name}")
        issue_certificate(session, tools, **job.payload)
    except Exception as error:  # one bad job must never stop the worker
        session.rollback()
        job = session.get_one(Job, job_id)
        job.error = f"{type(error).__name__}: {error}"[:500]
        job.status = "dead" if attempts >= MAX_ATTEMPTS else "waiting"
        job.run_after = now() + timedelta(seconds=5 * 2**attempts)
        session.commit()
        log.exception("job_failed", status=job.status)
    else:
        job.status, job.error = "done", None
        session.commit()
        log.info("job_done")
    finally:
        structlog.contextvars.unbind_contextvars("job_id", "attempt")
    return True


def main() -> None:
    configure_logs(get_settings().environment)
    tools = create_tools()
    stop = threading.Event()
    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, lambda *_: stop.set())  # finish this job, then leave

    log.info("worker_started")
    while not stop.is_set():
        with new_session() as session:
            worked = run_one_job(session, tools)
        if not worked:
            stop.wait(1)
    log.info("worker_stopped")


if __name__ == "__main__":
    main()
