"""
Job Description models.
Stores raw JD text and structured AI-extracted requirements.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSON
from app.utils.uuid_type import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base


class Job(Base):
    """
    A job description saved by the user.
    Can be created by pasting text or uploading a file.
    """
    __tablename__ = "jobs"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    job_title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=True)
    description = Column(Text, nullable=False)               # Raw JD text
    location = Column(String(255), nullable=True)
    employment_type = Column(String(100), nullable=True)     # Full-time, Contract, etc.

    # AI-extracted structured requirements
    parsed_requirements = Column(JSON, nullable=True)

    parse_status = Column(String(50), default="pending")     # pending | processing | done | failed

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="jobs")
    analyses = relationship("ResumeAnalysis", back_populates="job", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="job")
    interviews = relationship("Interview", back_populates="job")

    def __repr__(self) -> str:
        return f"<Job id={self.id} title={self.job_title} company={self.company}>"
