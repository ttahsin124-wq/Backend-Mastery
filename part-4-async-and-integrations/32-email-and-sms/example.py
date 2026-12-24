"""SMS behind an interface, a backup provider, SMS cost, email and OTP codes."""

import asyncio
import hashlib
import hmac
import math
import secrets
import time
from email.message import EmailMessage
from typing import Protocol


# ---------- the interface: business code knows only this ----------
class SmsSender(Protocol):
    async def send(self, to: str, text: str) -> str: ...


class ConsoleSms:
    """For development: prints instead of spending money."""

    async def send(self, to: str, text: str) -> str:
        print(f"   [SMS to {to}] {text}")
        return "console-1"


class BrokenProvider:
    async def send(self, to: str, text: str) -> str:
        raise ConnectionError("provider is down")


class WithBackup:
    """Also an SmsSender: tries each provider in order."""

    def __init__(self, *providers: SmsSender) -> None:
        self.providers = providers

    async def send(self, to: str, text: str) -> str:
        for provider in self.providers:
            try:
                return await provider.send(to, text)
            except ConnectionError as error:
                print(f"   {type(provider).__name__} failed ({error}), trying the next one")
        raise ConnectionError("all SMS providers failed")


print("1. backup provider")
assert asyncio.run(WithBackup(BrokenProvider(), ConsoleSms()).send("+8801712345678", "Hi"))

# ---------- how many SMS will I pay for? ----------
GSM = set(
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
)
GSM_DOUBLE = set("^{}\\[~]|€")  # these count as two


def sms_parts(text: str) -> int:
    if all(character in GSM | GSM_DOUBLE for character in text):
        length = sum(2 if character in GSM_DOUBLE else 1 for character in text)
        single, multi = 160, 153
    else:
        length = len(text.encode("utf-16-le")) // 2
        single, multi = 70, 67
    return 1 if length <= single else math.ceil(length / multi)


print("2. cost")
for text in ("a" * 160, "a" * 161, "ক" * 70, "a" * 159 + "✅"):
    print(f"   {len(text)} characters ending in {text[-1]!r}: pay for {sms_parts(text)} SMS")
assert [sms_parts("a" * 160), sms_parts("a" * 161)] == [1, 2]
assert [sms_parts("ক" * 70), sms_parts("a" * 159 + "✅")] == [1, 3]

# ---------- email with an attachment ----------
email = EmailMessage()
email["From"] = "Tea Shop <receipts@example.com>"
email["To"] = "rahim@example.com"
email["Subject"] = "Your receipt"
email.set_content("Thank you! Your receipt is attached.")  # for simple mail programs
email.add_alternative("<h1>Thank you!</h1><p>Your receipt is attached.</p>", subtype="html")
email.add_attachment(b"%PDF-1.7 ...", maintype="application", subtype="pdf", filename="r.pdf")
# To really send:  with smtplib.SMTP("localhost", 1025) as smtp: smtp.send_message(email)
print("3. email parts:", [part.get_content_type() for part in email.walk()])

# ---------- one-time codes ----------
KEY = secrets.token_bytes(32)
codes: dict[str, dict] = {}


def hash_code(phone: str, code: str) -> bytes:
    return hmac.new(KEY, f"{phone}:{code}".encode(), hashlib.sha256).digest()


def create_code(phone: str) -> str:
    code = f"{secrets.randbelow(1_000_000):06}"
    codes[phone] = {"hash": hash_code(phone, code), "expires": time.time() + 300, "tries": 5}
    return code


def check_code(phone: str, code: str) -> bool:
    saved = codes.get(phone)
    if not saved or time.time() > saved["expires"] or saved["tries"] <= 0:
        return False
    saved["tries"] -= 1
    if not hmac.compare_digest(saved["hash"], hash_code(phone, code)):
        return False
    del codes[phone]  # works only once
    return True


phone = "+8801712345678"
code = create_code(phone)
wrong = "000000" if code != "000000" else "111111"
assert not check_code(phone, wrong)
assert check_code(phone, code)
assert not check_code(phone, code)

code = create_code(phone)
wrong = "000000" if code != "000000" else "111111"
for _ in range(5):
    check_code(phone, wrong)
assert not check_code(phone, code)  # correct, but too many wrong tries before
print("4. OTP: wrong refused, correct accepted once, locked after 5 wrong tries")
