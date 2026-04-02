"""Authentication endpoints: register & login."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserCreate, UserResponse, LoginRequest, Token
from app.services.user_service import create_user, authenticate_user
from app.middleware.auth import create_access_token

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
    summary="Register a new user",
    description="Create a new user account. Default role is `viewer`.",
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, payload)


@router.post(
    "/login",
    response_model=Token,
    summary="Log in",
    description="Authenticate with email and password. Returns a JWT access token.",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, payload.email, payload.password)
    token = create_access_token(user.id, user.role.value)
    return Token(access_token=token)
