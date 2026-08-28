"""Pydantic schemas for feedback (rejection intelligence) and roadmap endpoints."""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class FeedbackCreateRequest(BaseModel):
    application_id: Optional[UUID] = None
    analysis_id: Optional[UUID] = None
    confirmed_feedback_text: Optional[str] = None


class RoadmapItem(BaseModel):
    title: str
    description: str
    priority: str              # high | medium | low
    reason: Optional[str] = None
    recommended_action: Optional[str] = None
    is_completed: bool = False


class FeedbackResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    application_id: Optional[UUID] = None
    analysis_id: Optional[UUID] = None
    confirmed_feedback: Optional[str] = None
    # ↑ Actual text provided by the employer (may be empty/null)

    ai_inferred_reasons: Optional[List[str]] = None
    # ↑ AI INFERENCE — clearly NOT confirmed employer feedback

    skill_gap_issues: Optional[List[str]] = None
    resume_issues: Optional[List[str]] = None
    interview_issues: Optional[List[str]] = None
    roadmap: Optional[List[RoadmapItem]] = None
    created_at: datetime
    updated_at: datetime
