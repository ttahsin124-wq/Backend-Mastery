"""Authenticated encryption, envelope encryption with rotation, blind index, signatures."""

import hashlib
import hmac
import os
import secrets

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat


# ---------- AES-GCM ----------
def encrypt(key: bytes, text: bytes, context: str) -> bytes:
    nonce = os.urandom(12)  # NEW for every message
    return nonce + AESGCM(key).encrypt(nonce, text, context.encode())


def decrypt(key: bytes, data: bytes, context: str) -> bytes:
    return AESGCM(key).decrypt(data[:12], data[12:], context.encode())


key = AESGCM.generate_key(bit_length=256)
secret = encrypt(key, b"NID 1990123456789", context="user:42")
assert decrypt(key, secret, "user:42") == b"NID 1990123456789"
assert encrypt(key, b"same", "x") != encrypt(key, b"same", "x")  # looks different each time

changed = secret[:-1] + bytes([secret[-1] ^ 1])
for name, data, context in (("one bit changed", changed, "user:42"), ("moved", secret, "user:7")):
    try:
        decrypt(key, data, context)
        raise AssertionError(name)
    except InvalidTag:
        print(f"{name}: refused")


# ---------- envelope encryption ----------
class PretendKms:
    """The master keys never leave this class. In real life: AWS KMS, Vault ..."""

    def __init__(self) -> None:
        self._keys = {1: AESGCM.generate_key(256)}
        self.newest = 1

    def rotate(self) -> None:
        self.newest += 1
        self._keys[self.newest] = AESGCM.generate_key(256)

    def wrap(self, data_key: bytes) -> tuple[int, bytes]:
        return self.newest, encrypt(self._keys[self.newest], data_key, "data-key")

    def unwrap(self, version: int, wrapped: bytes) -> bytes:
        return decrypt(self._keys[version], wrapped, "data-key")


kms = PretendKms()
data_key = AESGCM.generate_key(256)
row = {"key": kms.wrap(data_key), "document": encrypt(data_key, b"a very long document", "doc:1")}
del data_key  # only the encrypted form is stored

kms.rotate()
before = row["document"]
row["key"] = kms.wrap(kms.unwrap(*row["key"]))  # only the small key is encrypted again
assert row["key"][0] == 2 and row["document"] == before
assert decrypt(kms.unwrap(*row["key"]), row["document"], "doc:1") == b"a very long document"
print("master key changed without touching the document")

# ---------- blind index: find an encrypted value ----------
index_key = secrets.token_bytes(32)  # another key than the one for encryption


def blind_index(value: str) -> str:
    return hmac.new(index_key, value.strip().lower().encode(), hashlib.sha256).hexdigest()


users = [{"email": encrypt(key, b"rahim@x.com", "email"), "index": blind_index("rahim@x.com")}]
found = [user for user in users if user["index"] == blind_index("Rahim@X.com ")]
assert decrypt(key, found[0]["email"], "email") == b"rahim@x.com"
print("found an encrypted email without decrypting the table")

# ---------- signatures: everyone can check, only one can sign ----------
private = Ed25519PrivateKey.generate()
public = private.public_key()
print("public key:", public.public_bytes(Encoding.Raw, PublicFormat.Raw).hex()[:16], "...")
signature = private.sign(b"certificate for Nadia")
public.verify(signature, b"certificate for Nadia")  # no exception = real
try:
    public.verify(signature, b"certificate for Karim")
    raise AssertionError("a forged certificate was accepted")
except InvalidSignature:
    print("forged certificate: refused")
