# Final project: Certificate API

A school creates certificates for its students. Each one is a watermarked PDF with a QR code. The student gets it by email and SMS, and anyone can check online whether it's real.

It is small enough to read in an evening, and uses almost everything from the course.

```mermaid
flowchart LR
    T[Teacher] -->|POST /v1/certificates| A[API]
    A -->|202 Accepted| T
    A -->|certificate + job<br/>in one transaction| D[(PostgreSQL)]
    W[Worker] -->|takes a job| D
    W --> AI[AI sentence<br/>or a template]
    W --> P[PDF + watermark]
    W --> E[Email]
    W --> S[SMS]
    X[Employer scans the QR code] -->|GET /v1/verify/code| A
```

## Run it

```bash
cd capstone
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"     # put it in .env as CERT_JWT_SECRET

alembic upgrade head            # creates the tables
fastapi dev app/main.py         # terminal 1 → http://127.0.0.1:8000/docs
python -m app.worker            # terminal 2 (activate the .venv there too)
```

In `/docs`: create a user, press **Authorize** (your email goes in `username`), create a certificate, then download the PDF. Emails and SMS are only printed by the worker, so nothing costs money.

**With PostgreSQL, a mail catcher and Docker:** `docker compose up --build`, then open <http://localhost:8000/docs> and <http://localhost:8025> for the emails.

**Tests**, from the main folder: `pytest capstone --cov=capstone/app --cov-branch`

## Read the code in this order

| File | What to notice | Lesson |
|---|---|---|
| [`config.py`](app/config.py) | It won't start without a secret | 21 |
| [`schemas.py`](app/schemas.py) | Input and output are different models | 08, 09 |
| [`db.py`](app/db.py) | UNIQUE constraints do the real work | 14, 15 |
| [`main.py`](app/main.py) | Endpoints are only a few lines | 06, 12 |
| [`services.py`](app/services.py) | Rules without HTTP; the owner is in every query | 12, 22 |
| [`security.py`](app/security.py) | Argon2, JWT | 22 |
| [`errors.py`](app/errors.py) | One place for all errors | 13 |
| [`worker.py`](app/worker.py) | Every step can be repeated | 29 |
| [`gateways.py`](app/gateways.py) | SMS, email, AI behind small interfaces | 28, 32, 34 |
| [`pdf.py`](app/pdf.py) | Drawing and watermarking | 33 |
| [`logs.py`](app/logs.py) | A request id in every line | 25 |
| [`tests/`](tests) | What happens when things fail | 24 |

## Decisions and their price

- **The job queue is a database table.** The certificate and its job are saved in one transaction, so no job can be lost, and there is no extra server. The price: it won't handle thousands of jobs per second.
- **Plain `def` endpoints, not `async`.** Easier to read and safe with normal libraries. FastAPI runs them in threads.
- **SMS and email can repeat in one rare case:** if the worker dies after sending and before saving "sent". Without help from the provider this can't be fully prevented. We prefer sending twice to never sending.
- **Files are on a local disk.** Good for one server. With several you need object storage (lesson 20).
- **A normal template replaces the AI** when there's no key or the service fails. A nice sentence must never stop a certificate.

## Known limits

- The built-in PDF fonts have only Latin letters, so **a Bangla name won't be drawn correctly**. Lesson 33 explains what's needed.
- No rate limit, no email confirmation for new users, no refresh tokens. Add them before real use.

## Exercises

1. ⭐ Add `GET /v1/certificates?status=ready`, with tests.
2. ⭐ Add a new field `grade`, with a migration, and show it on the PDF.
3. ⭐⭐ Limit login to 5 tries per minute for each email.
4. ⭐⭐ Support Bangla names in the PDF.
5. ⭐⭐ Store the files in S3-compatible storage and return a presigned URL.
6. ⭐⭐⭐ Accept a CSV with 500 students and report the result for each row.
7. ⭐⭐⭐ Offer signed webhooks when a certificate is ready.
8. ⭐⭐⭐ Put it on the internet with HTTPS, and send the link to a friend.
