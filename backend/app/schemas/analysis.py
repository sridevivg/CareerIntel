"""Pydantic schemas for analysis endpoints (match, ATS, skill gaps, readiness)."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class AnalysisCreateRequest(BaseModel):
    resume_id: UUID
    job_id: UUID


class SkillBreakdown(BaseModel):
    skill: str
    status: str              # strong | partial | missing
    importance: str          # high | medium | low
    evidence: Optional[str] = None
    recommendation: Optional[str] = None


class SkillGapItem(BaseModel):
    skill: str
    status: str              # strong | partial | missing | critical
    importance: str
    reason: Optional[str] = None
    recommendation: Optional[str] = None


class ATSScores(BaseModel):
    overall_score: int = Field(..., ge=0, le=100)
    keyword_optimization: int = Field(..., ge=0, le=100)
    structure: int = Field(..., ge=0, le=100)
    formatting: int = Field(..., ge=0, le=100)
    section_completeness: int = Field(..., ge=0, le=100)
    job_relevance: int = Field(..., ge=0, le=100)
    achievement_quality: int = Field(..., ge=0, le=100)
    working_well: List[str] = []
    issues: List[str] = []
    recommendations: List[str] = []


class MatchScores(BaseModel):
    overall_score: int = Field(..., ge=0, le=100)
    skill_match: int = Field(..., ge=0, le=100)
    experience_match: int = Field(..., ge=0, le=100)
    project_relevance: int = Field(..., ge=0, le=100)
    education_match: int = Field(..., ge=0, le=100)
    keyword_coverage: int = Field(..., ge=0, le=100)
    semantic_similarity: int = Field(..., ge=0, le=100)
    skill_breakdown: List[SkillBreakdown] = []


class ResumeHealthScores(BaseModel):
    overall_score: int = Field(..., ge=0, le=100)
    section_scores: Dict[str, int] = {}
    good_sections: List[str] = []
    weak_sections: List[str] = []
    missing_sections: List[str] = []
    recommendations: List[str] = []


class AnalysisResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    resume_id: UUID
    job_id: UUID
    status: str
    resume_health: Optional[ResumeHealthScores] = None
    match: Optional[MatchScores] = None
    ats: Optional[ATSScores] = None
    skill_gaps: Optional[List[SkillGapItem]] = None
    created_at: datetime
    updated_at: datetime


class ReadinessResponse(BaseModel):
    resume_score: Optional[int] = None
    match_score: Optional[int] = None
    skill_score: Optional[int] = None
    interview_score: Optional[int] = None
    overall_score: Optional[int] = None
    label: Optional[str] = None
    # Label: Excellent | Good | Needs Improvement | Critical Gap
    # NOTE: This is readiness, NOT a hiring probability.
