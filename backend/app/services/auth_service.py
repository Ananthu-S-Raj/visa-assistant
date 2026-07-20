"""Lightweight JWT auth — no external dependencies beyond PyJWT."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import time
from typing import Any

from ..utils.helpers import new_id

logger = logging.getLogger(__name__)

_SECRET = os.getenv("JWT_SECRET", "visa-assistant-dev-secret-change-in-production")
_ALGORITHM = "HS256"
_TOKEN_TTL = 86400 * 7  # 7 days


# ── In-memory user store (swap with a real DB for production) ────────
_USERS: dict[str, dict[str, Any]] = {}


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ── Token helpers (pure-Python JWT, no PyJWT dependency) ──────────────


def _b64url_encode(data: bytes) -> str:
    import base64
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(s: str) -> bytes:
    import base64
    pad = 4 - len(s) % 4
    s += "=" * pad
    return base64.urlsafe_b64decode(s)


def create_token(user_id: str, email: str) -> str:
    header = _b64url_encode(json.dumps({"alg": _ALGORITHM, "typ": "JWT"}).encode())
    payload_data = {"sub": user_id, "email": email, "exp": int(time.time()) + _TOKEN_TTL}
    payload = _b64url_encode(json.dumps(payload_data).encode())
    sig_input = f"{header}.{payload}".encode()
    signature = hmac.new(_SECRET.encode(), sig_input, hashlib.sha256).digest()
    return f"{header}.{payload}.{_b64url_encode(signature)}"


def verify_token(token: str) -> dict[str, Any] | None:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        header, payload, sig = parts
        sig_input = f"{header}.{payload}".encode()
        expected = hmac.new(_SECRET.encode(), sig_input, hashlib.sha256).digest()
        actual = _b64url_decode(sig)
        if not hmac.compare_digest(expected, actual):
            return None
        data = json.loads(_b64url_decode(payload))
        if data.get("exp", 0) < time.time():
            return None
        return data
    except Exception:
        logger.exception("Token verification failed")
        return None


# ── User management ──────────────────────────────────────────────────


def register_user(email: str, password: str, full_name: str) -> dict[str, Any]:
    """Register a new user. Returns user dict or raises ValueError."""
    for u in _USERS.values():
        if u["email"] == email:
            raise ValueError("A user with this email already exists")

    user_id = new_id()
    user = {
        "id": user_id,
        "email": email,
        "full_name": full_name,
        "password_hash": _hash_password(password),
        "created_at": time.time(),
    }
    _USERS[user_id] = user
    logger.info("User registered: %s", email)
    return {"id": user_id, "email": email, "full_name": full_name}


def authenticate_user(email: str, password: str) -> dict[str, Any] | None:
    """Authenticate and return user dict, or None on failure."""
    for user in _USERS.values():
        if user["email"] == email:
            if hmac.compare_digest(user["password_hash"], _hash_password(password)):
                return {"id": user["id"], "email": user["email"], "full_name": user["full_name"]}
    return None


def get_current_user(token: str) -> dict[str, Any] | None:
    """Extract user from a Bearer token."""
    data = verify_token(token)
    if data is None:
        return None
    user = _USERS.get(data["sub"])
    if user is None:
        return None
    return {"id": user["id"], "email": user["email"], "full_name": user["full_name"]}
