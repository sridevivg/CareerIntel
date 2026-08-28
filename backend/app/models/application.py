"""
Application model — tracks job application status and history.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from app.utils.uuid_type import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base


class Application(Base):
    """Tracks a user's job application lifecycle."""
    __tablename__ = "applications"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(UUID(), ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True, index=True)

    company_name = Column(String(255), nullable=True)            # Denormalized for quick access
    job_title = Column(String(255), nullable=True)               # Denormalized for quick access
    status = Column(String(50), default="Applied", nullable=False)
    # Status values: Applied | Under Review | Interview | Selected | Rejected

    applied_date = Column(DateTime, default=datetime.utcnow, nullable=True)
    notes = Column(Text, nullable=True)
    source = Column(String(100), nullable=True)                  # Where application was submitted

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="applications")
    job = relationship("Job", back_populates="applications")
    feedbacks = relationship("Feedback", back_populates="application", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Application id={self.id} status={self.status}>"
