"""The HTTP layer: reads requests, calls services, returns answers."""

from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import APIRouter, Depends, FastAPI, Header, Query, Response, status
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import services
from app.config import get_settings
from app.db import Certificate, SessionDep, User, get_engine
from app.errors import AppError, Conflict, add_error_handlers
from app.logs import add_request_logs, configure_logs
from app.schemas import (
    CertificateIn,
    CertificateOut,
    CertificatePage,
    Problem,
    Token,
    UserIn,
    UserOut,
    Verification,
)
from app.security import CurrentUser, create_token
from app.worker import pdf_path


def start_and_stop() -> Iterator[None]:
    settings = get_settings()  # a missing secret stops the start right here
    configure_logs(settings.environment)
    yield
    get_engine().dispose()  # graceful shutdown: close the connection pool


app = FastAPI(
    title="Certificate API",
    version="1.0.0",
    description=(
        "Create watermarked PDF certificates, send them by email and SMS, "
        "and let anyone check if one is real."
    ),
    dependencies=[Depends(start_and_stop, scope="lifespan")],
    max_body_size=100_000,
)
add_request_logs(app)
add_error_handlers(app)

v1 = APIRouter(prefix="/v1")
NOT_FOUND: dict[int | str, Any] = {
    404: {"model": Problem, "description": "Doesn't exist, or isn't yours"}
}
CONFLICT: dict[int | str, Any] = {409: {"model": Problem}}


@v1.post("/users", status_code=201, tags=["users"], responses=CONFLICT)
def register(data: UserIn, session: SessionDep) -> UserOut:
    return UserOut.model_validate(services.register(session, data))


@v1.post("/auth/token", tags=["users"], responses={401: {"model": Problem}})
def log_in(form: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep) -> Token:
    """Send your email address in the field `username`."""
    user = services.log_in(session, form.username, form.password)
    return Token(access_token=create_token(user.id))


@v1.get("/users/me", tags=["users"])
def read_me(user: CurrentUser) -> UserOut:
    return UserOut.model_validate(user)


@v1.post("/certificates", status_code=202, tags=["certificates"], responses=CONFLICT)
def create_certificate(
    data: CertificateIn,
    user: CurrentUser,
    session: SessionDep,
    response: Response,
    idempotency_key: Annotated[str | None, Header(max_length=100)] = None,
) -> CertificateOut:
    """Accepts the order. The PDF, email and SMS follow in the background."""
    certificate = services.create_certificate(session, user, data, idempotency_key)
    response.headers["Location"] = f"/v1/certificates/{certificate.id}"
    return CertificateOut.model_validate(certificate)


@v1.get("/certificates", tags=["certificates"])
def list_certificates(
    user: CurrentUser,
    session: SessionDep,
    before: int | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> CertificatePage:
    rows, next_before = services.list_certificates(session, user, before, limit)
    items = [CertificateOut.model_validate(row) for row in rows]
    return CertificatePage(items=items, next_before=next_before)


@v1.get("/certificates/{certificate_id}", tags=["certificates"], responses=NOT_FOUND)
def read_certificate(certificate_id: int, user: CurrentUser, session: SessionDep) -> CertificateOut:
    return CertificateOut.model_validate(services.get_certificate(session, user, certificate_id))


@v1.get(
    "/certificates/{certificate_id}/pdf",
    tags=["certificates"],
    response_class=FileResponse,
    responses=NOT_FOUND | CONFLICT,
)
def download_pdf(certificate_id: int, user: CurrentUser, session: SessionDep) -> FileResponse:
    certificate = services.get_certificate(session, user, certificate_id)
    if certificate.status != "ready":
        raise Conflict(f"The PDF isn't available, the certificate is {certificate.status}")
    path = pdf_path(get_settings().storage_dir, certificate.code)
    return FileResponse(path, media_type="application/pdf", filename="certificate.pdf")


@v1.post("/certificates/{certificate_id}/revoke", tags=["certificates"], responses=NOT_FOUND)
def revoke_certificate(
    certificate_id: int, user: CurrentUser, session: SessionDep
) -> CertificateOut:
    row = services.revoke_certificate(session, user, certificate_id)
    return CertificateOut.model_validate(row)


@v1.get("/verify/{code}", tags=["public"], responses=NOT_FOUND)
def verify(code: str, session: SessionDep) -> Verification:
    """Public: the QR code on every certificate leads here."""
    row: tuple[Certificate, User] = services.verify_certificate(session, code)
    certificate, owner = row
    return Verification(
        valid=certificate.status == "ready",
        student_name=certificate.student_name,
        course=certificate.course,
        organisation=owner.organisation,
        issued_at=certificate.created_at,
    )


app.include_router(v1)


class NotReady(AppError):
    status = status.HTTP_503_SERVICE_UNAVAILABLE
    title = "Not ready"


@app.get("/health/live", tags=["health"])
def live() -> dict[str, str]:
    return {"status": "alive"}


@app.get("/health/ready", tags=["health"])
def ready(session: SessionDep) -> dict[str, str]:
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise NotReady("The database can't be reached") from error
    return {"status": "ready"}
