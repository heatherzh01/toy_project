from __future__ import annotations

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .crypto import hash_password, verify_password, create_jwt
from .deps import get_current_user_optional

# In-memory users for MVP only (replace with SQLite later)
_USERS: dict[str, dict[str, Any]] = {}

router = APIRouter()


class RegisterRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/register", response_model=AuthResponse)
async def register(req: RegisterRequest):
    if req.email in _USERS:
        raise HTTPException(status_code=400, detail="User exists")
    _USERS[req.email] = {"email": req.email, "password": hash_password(req.password)}
    token = create_jwt({"sub": req.email})
    return AuthResponse(access_token=token)


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest):
    user = _USERS.get(req.email)
    if not user or not verify_password(req.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_jwt({"sub": req.email})
    return AuthResponse(access_token=token)


@router.get("/me")
async def me(user: Optional[Dict[str, Any]] = Depends(get_current_user_optional)):
    return user or {"anon": True}
