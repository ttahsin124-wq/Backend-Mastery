"""Business rules. No HTTP in here (lesson 12)."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Certificate, Job, User
from app.errors import Conflict, NotFound, NotLoggedIn
from app.schemas import CertificateIn, UserIn
from app.security import dummy_hash, hasher


def register(session: Session, data: UserIn) -> User:
    user = User(
        email=data.email,
        organisation=data.organisation,
        password_hash=hasher.hash(data.password),
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError as error:  # the UNIQUE constraint is the real guarantee
        session.rollback()
        raise Conflict("This email address is already registered") from error
    return user


def log_in(session: Session, email: str, password: str) -> User:
    user = session.scalar(select(User).where(User.email == email.lower()))
    correct = hasher.verify(password, user.password_hash if user else dummy_hash())
    if user is None or not correct:
        raise NotLoggedIn("Wrong email or password")
    return user


def _same_request(certificate: Certificate, data: CertificateIn) -> bool:
    return all(getattr(certificate, name) == value for name, value in data.model_dump().items())


def create_certificate(
    session: Session, owner: User, data: CertificateIn, key: str | None
) -> Certificate:
    owner_id = owner.id
    certificate = Certificate(owner_id=owner_id, idempotency_key=key, **data.model_dump())
    session.add(certificate)
    try:
        session.flush()  # gives the certificate its id
        # The certificate and its job are saved together, or not at all (lesson 36).
        session.add(Job(name="issue_certificate", payload={"certificate_id": certificate.id}))
        session.commit()
        return certificate
    except IntegrityError:
        session.rollback()

    # The key was used before: this is a retry, so return the first result.
    query = select(Certificate).where(
        Certificate.owner_id == owner_id, Certificate.idempotency_key == key
    )
    existing = session.scalar(query)
    if existing is None or not _same_request(existing, data):
        raise Conflict("This Idempotency-Key was already used for a different certificate")
    return existing


def list_certificates(
    session: Session, owner: User, before: int | None, limit: int
) -> tuple[list[Certificate], int | None]:
    query = select(Certificate).where(Certificate.owner_id == owner.id)
    if before is not None:
        query = query.where(Certificate.id < before)
    # One extra row tells us if there is another page.
    rows = list(session.scalars(query.order_by(Certificate.id.desc()).limit(limit + 1)))
    page = rows[:limit]
    return page, page[-1].id if len(rows) > limit else None


def get_certificate(session: Session, owner: User, certificate_id: int) -> Certificate:
    # The owner is part of the query, so nobody can read a stranger's certificate.
    query = select(Certificate).where(
        Certificate.id == certificate_id, Certificate.owner_id == owner.id
    )
    certificate = session.scalar(query)
    if certificate is None:
        raise NotFound("Certificate not found")
    return certificate


def revoke_certificate(session: Session, owner: User, certificate_id: int) -> Certificate:
    certificate = get_certificate(session, owner, certificate_id)
    certificate.status = "revoked"  # doing this twice changes nothing: idempotent
    session.commit()
    return certificate


def verify_certificate(session: Session, code: str) -> tuple[Certificate, User]:
    query = select(Certificate, User).join(User).where(Certificate.code == code)
    row = session.execute(query).one_or_none()
    if row is None:
        raise NotFound("There is no certificate with this code")
    return row[0], row[1]
