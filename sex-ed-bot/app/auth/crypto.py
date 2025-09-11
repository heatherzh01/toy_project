from __future__ import annotations

import os
import time
from typing import Any
from argon2 import PasswordHasher
import jwt
from cryptography.fernet import Fernet


_ph = PasswordHasher()


def hash_password(password: str) -> str:
    return _ph.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    try:
        return _ph.verify(hashed, password)
    except Exception:
        return False


def create_jwt(payload: dict[str, Any], exp_seconds: int = 3600) -> str:
    secret = os.getenv("JWT_SECRET", "dev_jwt")
    payload = {**payload, "exp": int(time.time()) + exp_seconds}
    return jwt.encode(payload, secret, algorithm="HS256")


def get_fernet() -> Fernet:
    key = os.getenv("SECRET_KEY", None)
    if not key or len(key) < 32:
        # Derive a 32-byte key from provided string for demo purposes
        key = (os.getenv("SECRET_KEY", "dev_secret").ljust(32, "0")).encode()
        key = Fernet.generate_key()  # NOT deterministic, replace with KDF in prod
    return Fernet(key)
