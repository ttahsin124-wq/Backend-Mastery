"""OAuth with state and PKCE against a pretend provider, and TOTP codes."""

import base64
import hashlib
import hmac
import secrets
import struct
from urllib.parse import parse_qs, urlencode, urlsplit


# ==================== OAuth 2 with PKCE ====================
def base64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def challenge_of(verifier: str) -> str:
    return base64url(hashlib.sha256(verifier.encode()).digest())


class Provider:
    """Pretends to be Google."""

    REDIRECT = "https://shop.example.com/callback"

    def __init__(self) -> None:
        self.codes: dict[str, str] = {}

    def user_logs_in(self, url: str) -> str:
        query = {key: values[0] for key, values in parse_qs(urlsplit(url).query).items()}
        assert query["redirect_uri"] == self.REDIRECT  # exactly equal, not "starts with"
        assert query["code_challenge_method"] == "S256"
        code = secrets.token_urlsafe(16)
        self.codes[code] = query["code_challenge"]
        return f"{self.REDIRECT}?{urlencode({'code': code, 'state': query['state']})}"

    def exchange(self, code: str, verifier: str) -> str:
        challenge = self.codes.pop(code, None)  # works only once
        if challenge is None or not hmac.compare_digest(challenge, challenge_of(verifier)):
            raise PermissionError("invalid_grant")
        return "access-token"


provider = Provider()


def start_login(session: dict[str, str]) -> str:
    session["state"] = secrets.token_urlsafe(16)
    session["verifier"] = secrets.token_urlsafe(48)
    return "https://provider.example.com/authorize?" + urlencode(
        {
            "response_type": "code",
            "client_id": "shop",
            "redirect_uri": Provider.REDIRECT,
            "scope": "openid email",
            "state": session["state"],
            "code_challenge": challenge_of(session["verifier"]),
            "code_challenge_method": "S256",
        }
    )


def callback(session: dict[str, str], url: str) -> str:
    query = {key: values[0] for key, values in parse_qs(urlsplit(url).query).items()}
    if not hmac.compare_digest(query["state"], session.pop("state", "")):
        raise PermissionError("the state is wrong: this login was not started here")
    return provider.exchange(query["code"], session.pop("verifier"))


rahim: dict[str, str] = {}
back = provider.user_logs_in(start_login(rahim))
assert callback(rahim, back) == "access-token"
print("normal login works")

victim: dict[str, str] = {}
start_login(victim)
attacker: dict[str, str] = {}
attackers_url = provider.user_logs_in(start_login(attacker))
try:
    callback(victim, attackers_url)
    raise AssertionError("the victim is now in the attacker's account")
except PermissionError as error:
    print("stopped by state:", error)

stolen_code = parse_qs(urlsplit(attackers_url).query)["code"][0]
try:
    provider.exchange(stolen_code, verifier="guessed")
    raise AssertionError("a stolen code worked")
except PermissionError as error:
    print("stopped by PKCE:", error)


# ==================== TOTP: the code in an authenticator app ====================
def totp(secret: bytes, at: float, digits: int = 6, step: int = 30) -> str:
    counter = struct.pack(">Q", int(at) // step)
    digest = hmac.new(secret, counter, hashlib.sha1).digest()  # SHA-1 is part of the standard
    start = digest[-1] & 0x0F
    number = struct.unpack(">I", digest[start : start + 4])[0] & 0x7FFFFFFF
    return str(number % 10**digits).zfill(digits)


assert totp(b"12345678901234567890", at=59, digits=8) == "94287082"  # test value of RFC 6238


class TotpCheck:
    def __init__(self, secret: bytes) -> None:
        self.secret, self.last_used_step = secret, -1

    def verify(self, code: str, now: float) -> bool:
        for offset in (-1, 0, 1):  # the phone's clock may be a little wrong
            step = int(now) // 30 + offset
            correct = totp(self.secret, step * 30)
            if step > self.last_used_step and hmac.compare_digest(correct, code):
                self.last_used_step = step  # the same code never works twice
                return True
        return False


secret = secrets.token_bytes(20)
check, now = TotpCheck(secret), 1_790_000_000
code = totp(secret, now)
print("code on the phone:", code)
assert check.verify(code, now + 20)
assert not check.verify(code, now + 21)  # someone looked over the shoulder
later = totp(secret, now + 300)
assert not TotpCheck(secret).verify(later, now)
print("right code: yes, the same again: no, a code from the future: no")
