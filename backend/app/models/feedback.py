"""
Feedback models — rejection intelligence and improvement roadmap.
Critical distinction: confirmed employer feedback vs AI-inferred reasons.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSON
from app.utils.uuid_type import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base


class Feedback(Base):
    """
    Rejection intelligence and improvement feedback.
    Strictly separates confirmed employer feedback from AI inference.
    NEVER label AI inference as confirmed feedback.
    """
    __tablename__ = "feedbacks"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    application_id = Column(UUID(), ForeignKey("applications.id", ondelete="SET NULL"), nullable=True)
    analysis_id = Column(UUID(), ForeignKey("resume_analyses.id", ondelete="SET NULL"), nullable=True)

    # Confirmed employer feedback (actual text from employer — may be empty)
    confirmed_feedback_text = Column(Text, nullable=True)

    # AI-generated inferred reasons (clearly labeled as AI inference)
    ai_inferred_reasons = Column(JSON, nullable=True)            # List of reason strings
    skill_gap_issues = Column(JSON, nullable=True)
    resume_issues = Column(JSON, nullable=True)
    interview_issues = Column(JSON, nullable=True)

    # Improvement roadmap
    roadmap = Column(JSON, nullable=True)                        # List of roadmap item objects

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="feedbacks")
    application = relationship("Application", back_populates="feedbacks")
    analysis = relationship("ResumeAnalysis", back_populates="feedbacks")

    def __repr__(self) -> str:
        return f"<Feedback id={self.id} user={self.user_id}>"
