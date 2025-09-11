from __future__ import annotations

from typing import Any, Dict, Optional
from fastapi import Header
import jwt
import os


async def get_current_user_optional(
    authorization: Optional[str] = Header(default=None),
    x_anonymous: Optional[str] = Header(default=None, alias="X-Anonymous"),
) -> Optional[Dict[str, Any]]:
    if x_anonymous and x_anonymous.lower() == "true":
        return None
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, os.getenv("JWT_SECRET", "dev_jwt"), algorithms=["HS256"])  # type: ignore[arg-type]
        return {"user_id": payload.get("sub")}
    except Exception:
        return None
