"""
Interview models — sessions, questions, answers, and evaluations.
The backend controls adaptive question flow; the frontend only submits answers.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON
from app.utils.uuid_type import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base


class Interview(Base):
    """An adaptive mock interview session."""
    __tablename__ = "interviews"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(UUID(), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    job_id = Column(UUID(), ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True)

    interview_type = Column(String(50), default="mixed")         # technical | behavioral | mixed
    status = Column(String(50), default="pending")               # pending | in_progress | completed | abandoned
    total_questions = Column(Integer, default=10)
    current_question_index = Column(Integer, default=0)
    context = Column(JSON, nullable=True)                        # Adaptive state kept server-side

    # Scores (populated after completion)
    overall_score = Column(Integer, nullable=True)
    technical_score = Column(Integer, nullable=True)
    problem_solving_score = Column(Integer, nullable=True)
    communication_score = Column(Integer, nullable=True)
    completeness_score = Column(Integer, nullable=True)
    jd_relevance_score = Column(Integer, nullable=True)

    # Evaluation summary
    strengths = Column(JSON, nullable=True)
    weaknesses = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    evaluation_summary = Column(Text, nullable=True)

    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="interviews")
    resume = relationship("Resume", back_populates="interviews")
    job = relationship("Job", back_populates="interviews")
    questions = relationship("InterviewQuestion", back_populates="interview", cascade="all, delete-orphan",
                             order_by="InterviewQuestion.question_number")


class InterviewQuestion(Base):
    """A single interview question within a session."""
    __tablename__ = "interview_questions"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    interview_id = Column(UUID(), ForeignKey("interviews.id", ondelete="CASCADE"), nullable=False, index=True)

    question_number = Column(Integer, nullable=False)
    category = Column(String(100), nullable=True)                # technical | behavioral | situational
    question_text = Column(Text, nullable=False)
    expected_themes = Column(JSON, nullable=True)                # What a strong answer should cover
    difficulty = Column(String(20), nullable=True)               # easy | medium | hard

    # Answer
    candidate_answer = Column(Text, nullable=True)
    answered_at = Column(DateTime, nullable=True)

    # Evaluation (populated after interview completes)
    score = Column(Integer, nullable=True)                       # 0–100
    strength = Column(Text, nullable=True)
    weakness = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    interview = relationship("Interview", back_populates="questions")
