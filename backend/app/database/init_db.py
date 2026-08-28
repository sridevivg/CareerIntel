"""
Database initialization utility.
Creates all tables from the current models.
Used as a fallback when Alembic is not available.
"""
import logging

from app.database.base import Base, import_all_models
from app.database.session import engine

logger = logging.getLogger(__name__)


def init_db() -> None:
    """
    Create all database tables.
    This is safe to call on startup — it only creates missing tables.
    For production, use Alembic migrations instead.
    """
    try:
        import_all_models()
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created/verified successfully.")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
