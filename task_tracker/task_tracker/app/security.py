from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass

from app.exceptions import TokenExpiredError, TokenInvalidError

_ALGORITHM = "pbkdf2_sha256"
_SALT_BYTES = 16
_MAX_PASSWORD_LENGTH = 128
_MAX_TOKEN_LENGTH = 2048


def _pbkdf2(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


def hash_password(password: str, iterations: int) -> str:
    if not password or len(password) > _MAX_PASSWORD_LENGTH:
        raise ValueError("Недопустимая длина пароля")
    salt = secrets.token_bytes(_SALT_BYTES)
    digest = _pbkdf2(password, salt, iterations)
    return f"{_ALGORITHM}${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    if not password or len(password) > _MAX_PASSWORD_LENGTH:
        return False
    try:
        algorithm, iterations_str, salt_hex, hash_hex = password_hash.split("$")
        if algorithm != _ALGORITHM:
            return False
        iterations = int(iterations_str)
        if iterations <= 0:
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(_pbkdf2(password, salt, iterations), expected)


@dataclass(frozen=True)
class TokenPayload:
    sub: int
    exp: int
    iat: int


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.b64decode(value + padding, altchars=b"-_", validate=True)


def _sign(payload_b64: str, secret_key: str) -> bytes:
    return hmac.new(secret_key.encode("utf-8"), payload_b64.encode("ascii"), hashlib.sha256).digest()


def create_access_token(user_id: int, secret_key: str, expires_minutes: int) -> str:
    now = int(time.time())
    payload = {"sub": str(user_id), "iat": now, "exp": now + expires_minutes * 60}
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature_b64 = _b64url_encode(_sign(payload_b64, secret_key))
    return f"{payload_b64}.{signature_b64}"


def decode_access_token(token: str, secret_key: str) -> TokenPayload:
    if not token or len(token) > _MAX_TOKEN_LENGTH or not token.isascii():
        raise TokenInvalidError()
    parts = token.split(".")
    if len(parts) != 2:
        raise TokenInvalidError()
    payload_b64, signature_b64 = parts
    try:
        signature = _b64url_decode(signature_b64)
    except (binascii.Error, ValueError):
        raise TokenInvalidError() from None
    if not hmac.compare_digest(signature, _sign(payload_b64, secret_key)):
        raise TokenInvalidError()
    try:
        payload = json.loads(_b64url_decode(payload_b64))
    except (binascii.Error, ValueError, UnicodeDecodeError):
        raise TokenInvalidError() from None
    if not isinstance(payload, dict):
        raise TokenInvalidError()
    sub_raw = payload.get("sub")
    if not isinstance(sub_raw, str) or not sub_raw.isdigit():
        raise TokenInvalidError()
    try:
        sub = int(sub_raw)
        exp = payload["exp"]
        iat = payload.get("iat", 0)
    except (KeyError, TypeError, ValueError):
        raise TokenInvalidError() from None
    if not isinstance(exp, int) or isinstance(exp, bool):
        raise TokenInvalidError()
    if not isinstance(iat, int) or isinstance(iat, bool):
        raise TokenInvalidError()
    if sub <= 0:
        raise TokenInvalidError()
    if exp <= int(time.time()):
        raise TokenExpiredError()
    return TokenPayload(sub=sub, exp=exp, iat=iat)