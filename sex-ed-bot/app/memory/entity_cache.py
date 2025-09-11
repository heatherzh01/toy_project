from __future__ import annotations

from typing import Any, Dict
from . import convo_index
from app.auth.crypto import get_fernet

_store: Dict[str, bytes] = {}


def put(user_id: str, key: str, value: Dict[str, Any]) -> None:
    f = get_fernet()
    data = str(value).encode()
    _store[f"{user_id}:{key}"] = f.encrypt(data)


def get(user_id: str, key: str) -> Dict[str, Any] | None:
    f = get_fernet()
    enc = _store.get(f"{user_id}:{key}")
    if not enc:
        return None
    try:
        dec = f.decrypt(enc)
        # NOTE: using eval for demo only; replace with JSON
        return eval(dec.decode())  # noqa: S307
    except Exception:
        return None
