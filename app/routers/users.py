"""User management endpoints (admin-only except /me)."""
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, RoleEnum
from app.schemas.user import UserResponse, UserUpdate, PasswordChange
from app.middleware.auth import get_current_user
from app.middleware.rbac import require_roles
from app.services import user_service

router = APIRouter(prefix="/api/users", tags=["Users"])


# ── Self ────────────────────────────────────────────────────────────────


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put(
    "/me/password",
    status_code=204,
    summary="Change own password",
)
def change_own_password(
    payload: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_service.change_password(db, current_user, payload.current_password, payload.new_password)


# ── Admin-only ──────────────────────────────────────────────────────────


@router.get(
    "/",
    response_model=List[UserResponse],
    summary="List all users (Admin)",
)
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    return user_service.list_users(db, skip=skip, limit=limit)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get a user by ID (Admin)",
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        from fastapi import HTTPException, status

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update a user (Admin)",
    description="Allows an admin to update a user's name, role, or active status.",
)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    return user_service.update_user(db, user_id, payload)


@router.delete(
    "/{user_id}",
    status_code=204,
    summary="Delete a user (Admin)",
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    user_service.delete_user(db, user_id)
