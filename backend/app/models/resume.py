"""
Resume models — file storage, versions, and parsed content.
"""
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey,
    Integer, String, Text
)
from sqlalchemy.dialects.postgresql import JSON
from app.utils.uuid_type import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base


class Resume(Base):
    """
    Represents an uploaded resume document.
    A user may have multiple resumes; one can be marked as default.
    """
    __tablename__ = "resumes"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # File metadata
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)   # UUID-based safe filename
    file_type = Column(String(10), nullable=False)           # pdf | docx
    file_size_bytes = Column(Integer, nullable=False)
    storage_path = Column(String(500), nullable=False)       # Relative path within uploads dir

    # Content
    raw_text = Column(Text, nullable=True)                   # Full extracted text

    # Parsed structured data (JSON blob)
    parsed_data = Column(JSON, nullable=True)               # Contact, skills, experience, etc.

    # Metadata
    title = Column(String(255), nullable=True)               # User-supplied label
    is_default = Column(Boolean, default=False, nullable=False)
    parse_status = Column(String(50), default="pending")     # pending | processing | done | failed
    parse_error = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="resumes")
    analyses = relationship("ResumeAnalysis", back_populates="resume", cascade="all, delete-orphan")
    interviews = relationship("Interview", back_populates="resume")
    improvements = relationship("ResumeImprovement", back_populates="resume", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Resume id={self.id} user={self.user_id} file={self.original_filename}>"


class ResumeImprovement(Base):
    """
    Evidence-based improvement suggestions for a resume section.
    """
    __tablename__ = "resume_improvements"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    resume_id = Column(UUID(), ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)

    section = Column(String(100), nullable=False)            # e.g. "experience", "summary"
    original_text = Column(Text, nullable=True)
    suggested_text = Column(Text, nullable=False)
    reason = Column(Text, nullable=True)
    evidence = Column(Text, nullable=True)                   # Grounded in actual resume content
    improvement_type = Column(String(100), nullable=True)    # e.g. "quantify", "action_verb"
    status = Column(String(20), default="pending")           # pending | accepted | rejected | edited
    edited_text = Column(Text, nullable=True)                # If user edited before accepting

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    resume = relationship("Resume", back_populates="improvements")
