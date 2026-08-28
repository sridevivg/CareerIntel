"""
Analysis models — Resume Analysis, Match Analysis, ATS Analysis, Skill Gaps.
All scores normalized to 0–100 integers.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON
from app.utils.uuid_type import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base


class ResumeAnalysis(Base):
    """
    Comprehensive analysis linking a Resume to a Job.
    Contains sub-analyses: match, ATS, and skill gaps.
    """
    __tablename__ = "resume_analyses"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(UUID(), ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(UUID(), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)

    # ── Resume Health ─────────────────────────────────────────────────────────
    resume_health_score = Column(Integer, nullable=True)         # 0–100
    resume_section_scores = Column(JSON, nullable=True)
    resume_good_sections = Column(JSON, nullable=True)
    resume_weak_sections = Column(JSON, nullable=True)
    resume_missing_sections = Column(JSON, nullable=True)
    resume_recommendations = Column(JSON, nullable=True)

    # ── Match Scores ──────────────────────────────────────────────────────────
    overall_match_score = Column(Integer, nullable=True)
    skill_match_score = Column(Integer, nullable=True)
    experience_match_score = Column(Integer, nullable=True)
    project_relevance_score = Column(Integer, nullable=True)
    education_match_score = Column(Integer, nullable=True)
    keyword_coverage_score = Column(Integer, nullable=True)
    semantic_similarity_score = Column(Integer, nullable=True)
    match_explanations = Column(JSON, nullable=True)             # Per-skill breakdown

    # ── ATS ───────────────────────────────────────────────────────────────────
    ats_overall_score = Column(Integer, nullable=True)
    ats_keyword_optimization = Column(Integer, nullable=True)
    ats_structure_score = Column(Integer, nullable=True)
    ats_formatting_score = Column(Integer, nullable=True)
    ats_section_completeness = Column(Integer, nullable=True)
    ats_job_relevance = Column(Integer, nullable=True)
    ats_achievement_quality = Column(Integer, nullable=True)
    ats_working_well = Column(JSON, nullable=True)
    ats_issues = Column(JSON, nullable=True)
    ats_recommendations = Column(JSON, nullable=True)

    # ── Skill Gaps ────────────────────────────────────────────────────────────
    skill_gaps = Column(JSON, nullable=True)                     # List of skill gap objects

    # ── Status ───────────────────────────────────────────────────────────────
    status = Column(String(50), default="pending")               # pending | processing | done | failed
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="analyses")
    resume = relationship("Resume", back_populates="analyses")
    job = relationship("Job", back_populates="analyses")
    readiness_scores = relationship("ReadinessScore", back_populates="analysis", cascade="all, delete-orphan")
    feedbacks = relationship("Feedback", back_populates="analysis")

    def __repr__(self) -> str:
        return f"<ResumeAnalysis id={self.id} score={self.overall_match_score}>"


class ReadinessScore(Base):
    """
    Career readiness composite score for a candidate at a point in time.
    NOT a hiring probability — measures preparedness only.
    """
    __tablename__ = "readiness_scores"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = Column(UUID(), ForeignKey("resume_analyses.id", ondelete="CASCADE"), nullable=True)

    resume_score = Column(Integer, nullable=True)
    match_score = Column(Integer, nullable=True)
    skill_score = Column(Integer, nullable=True)
    interview_score = Column(Integer, nullable=True)
    overall_score = Column(Integer, nullable=True)
    label = Column(String(50), nullable=True)                    # Excellent | Good | Needs Improvement | Critical Gap

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    analysis = relationship("ResumeAnalysis", back_populates="readiness_scores")
