"""
FastAPI dependency injection.
Provides reusable dependencies for DB sessions and authenticated users.
"""
import logging
from typing import Generator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.database.session import SessionLocal

logger = logging.getLogger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)


# ── Database ──────────────────────────────────────────────────────────────────
def get_db() -> Generator:
    """Yield a SQLAlchemy database session, always closing it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Authentication ─────────────────────────────────────────────────────────────
def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    """
    Extract and validate Bearer JWT from the Authorization header.
    Returns the authenticated user's UUID string.
    Raises UnauthorizedError if token is missing or invalid.
    """
    if not credentials:
        raise UnauthorizedError("No authentication credentials provided.")

    user_id = decode_access_token(credentials.credentials)
    if not user_id:
        raise UnauthorizedError("Invalid or expired authentication token.")

    return user_id


def get_current_user(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """
    Return the full User ORM object for the authenticated request.
    Raises UnauthorizedError if the user no longer exists in the database.
    """
    # Import here to avoid circular imports
    from app.models.user import User

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise UnauthorizedError("User account not found.")
    if not user.is_active:
        raise ForbiddenError("User account is disabled.")
    return user
