"""
SQLAlchemy engine and session factory.
All database access goes through SessionLocal.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,       # Verify connections before use
    pool_size=10,
    max_overflow=20,
    echo=settings.debug,      # Log SQL in debug mode
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
