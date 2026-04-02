"""Pydantic schemas for User-related request/response payloads."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models.user import RoleEnum


# ── Auth ────────────────────────────────────────────────────────────────


class Token(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Decoded JWT payload subset."""

    user_id: int
    role: RoleEnum


# ── User Create / Update ───────────────────────────────────────────────


class UserCreate(BaseModel):
    """Payload for creating a new user (self-registration)."""

    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    role: RoleEnum = RoleEnum.VIEWER


class UserUpdate(BaseModel):
    """Payload for updating an existing user (admin operation)."""

    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[RoleEnum] = None
    is_active: Optional[bool] = None


class PasswordChange(BaseModel):
    """Payload for changing a user's own password."""

    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


# ── User Response ──────────────────────────────────────────────────────


class UserResponse(BaseModel):
    """Safe user representation (no password hash)."""

    id: int
    email: str
    full_name: str
    role: RoleEnum
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Login ──────────────────────────────────────────────────────────────


class LoginRequest(BaseModel):
    """Credentials for logging in."""

    email: EmailStr
    password: str
