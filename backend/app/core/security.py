"""
Security utilities — password hashing and JWT token management.
Never expose raw JWT secrets or passwords in logs.
"""
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

import hashlib

# ── Password hashing ──────────────────────────────────────────────────────────
# Using sha256 pre-hashing to work around bcrypt's 72-byte limit.
# We hash the SHA-256 digest (always 64 hex chars = well within 72 bytes).
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _prehash(plain_password: str) -> str:
    """SHA-256 pre-hash to safely handle passwords longer than 72 bytes."""
    return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()


def hash_password(plain_password: str) -> str:
    """Return bcrypt hash of the pre-hashed password."""
    return pwd_context.hash(_prehash(plain_password))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against its bcrypt hash."""
    return pwd_context.verify(_prehash(plain_password), hashed_password)


# ── JWT ───────────────────────────────────────────────────────────────────────
def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a signed JWT access token.
    subject: typically the user's UUID string.
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {
        "sub": subject,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access",
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> Optional[str]:
    """
    Decode and validate a JWT token.
    Returns the subject (user ID) string, or None if invalid/expired.
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        subject: Optional[str] = payload.get("sub")
        return subject
    except JWTError:
        return None
