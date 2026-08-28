"""Auth router — register, login, and current user."""
import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.auth import AuthResponse, RegisterRequest, LoginRequest
from app.schemas.user import UserPublic
from app.services import auth_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=201, summary="Register a new user account")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    user = auth_service.register_user(db, data)
    from app.core.security import create_access_token
    token = create_access_token(subject=str(user.id))
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=UserPublic.model_validate(user),
    )


@router.post("/login", response_model=AuthResponse, summary="Login and receive a JWT token")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user, token = auth_service.login_user(db, data)
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=UserPublic.model_validate(user),
    )


@router.get("/me", response_model=UserPublic, summary="Get the authenticated user's profile")
def get_me(current_user=Depends(get_current_user)):
    return UserPublic.model_validate(current_user)
