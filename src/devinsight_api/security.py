"""Password hashing and short-lived HMAC bearer tokens.

Use JWT_SECRET_KEY from the environment in deployed environments. The generated
fallback is intentionally process-local and invalidates tokens after restart.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import time

_TOKEN_SECRET = os.getenv("JWT_SECRET_KEY") or secrets.token_urlsafe(48)
TOKEN_TTL_SECONDS = 60 * 60


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return "scrypt$" + base64.urlsafe_b64encode(salt).decode() + "$" + base64.urlsafe_b64encode(derived).decode()


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, salt_text, digest_text = stored_hash.split("$", 2)
        if algorithm != "scrypt":
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode())
        expected = base64.urlsafe_b64decode(digest_text.encode())
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=len(expected))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def create_access_token(username: str, role: str) -> str:
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"sub": username, "role": role, "iat": now, "exp": now + TOKEN_TTL_SECONDS}
    signing_input = _b64url(json.dumps(header, separators=(",", ":")).encode()) + "." + _b64url(
        json.dumps(payload, separators=(",", ":")).encode()
    )
    signature = hmac.new(_TOKEN_SECRET.encode(), signing_input.encode(), hashlib.sha256).digest()
    return signing_input + "." + _b64url(signature)


def decode_access_token(token: str) -> dict:
    try:
        header_text, payload_text, signature_text = token.split(".")
        signing_input = header_text + "." + payload_text
        expected = hmac.new(_TOKEN_SECRET.encode(), signing_input.encode(), hashlib.sha256).digest()
        supplied = base64.urlsafe_b64decode(signature_text + "=" * (-len(signature_text) % 4))
        if not hmac.compare_digest(expected, supplied):
            raise ValueError("Invalid token signature.")
        payload = json.loads(base64.urlsafe_b64decode(payload_text + "=" * (-len(payload_text) % 4)))
        if payload.get("exp", 0) <= int(time.time()) or not payload.get("sub"):
            raise ValueError("Token expired or invalid.")
        return payload
    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid or expired access token.") from exc
