"""
Auth service — registration, login, and user resolution.
"""
import logging

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest
from app.utils.validators import validate_password_strength

logger = logging.getLogger(__name__)


def register_user(db: Session, data: RegisterRequest) -> User:
    """
    Create a new user account.
    Raises ConflictError if email is already registered.
    """
    # Validate password strength
    error = validate_password_strength(data.password)
    if error:
        from app.core.exceptions import ValidationError
        raise ValidationError(error)

    # Check for duplicate email
    existing = db.query(User).filter(User.email == data.email.lower()).first()
    if existing:
        raise ConflictError("An account with this email address already exists.")

    user = User(
        email=data.email.lower().strip(),
        full_name=data.full_name.strip(),
        hashed_password=hash_password(data.password),
        is_active=True,
        is_verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"New user registered: {user.email}")
    return user


def login_user(db: Session, data: LoginRequest) -> tuple:
    """
    Authenticate a user and return (user, access_token).
    Raises UnauthorizedError on invalid credentials.
    """
    user = db.query(User).filter(User.email == data.email.lower()).first()
    if not user:
        raise UnauthorizedError("Invalid email or password.")

    if not verify_password(data.password, user.hashed_password):
        logger.warning(f"Failed login attempt for: {data.email}")
        raise UnauthorizedError("Invalid email or password.")

    if not user.is_active:
        raise UnauthorizedError("This account has been deactivated.")

    token = create_access_token(subject=str(user.id))
    return user, token
