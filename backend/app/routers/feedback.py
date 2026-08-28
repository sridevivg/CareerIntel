"""Feedback router — rejection intelligence and improvement roadmap."""
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.feedback import FeedbackCreateRequest, FeedbackResponse, RoadmapItem
from app.services import feedback_service

router = APIRouter(prefix="/feedback", tags=["Feedback & Roadmap"])


@router.post("", response_model=FeedbackResponse, status_code=201,
             summary="Generate rejection intelligence and improvement roadmap")
def create_feedback(
    data: FeedbackCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    feedback = feedback_service.create_feedback(
        db=db,
        user_id=current_user.id,
        application_id=data.application_id,
        analysis_id=data.analysis_id,
        confirmed_feedback_text=data.confirmed_feedback_text,
    )
    return _map_feedback(feedback)


@router.get("/{feedback_id}", response_model=FeedbackResponse,
            summary="Get feedback and roadmap (clearly labels AI inference vs confirmed feedback)")
def get_feedback(
    feedback_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    feedback = feedback_service.get_feedback(db, feedback_id, current_user.id)
    return _map_feedback(feedback)


def _map_feedback(feedback) -> FeedbackResponse:
    roadmap = None
    if feedback.roadmap:
        roadmap = [
            RoadmapItem(**item) if isinstance(item, dict) else item
            for item in feedback.roadmap
        ]
    return FeedbackResponse(
        id=feedback.id,
        user_id=feedback.user_id,
        application_id=feedback.application_id,
        analysis_id=feedback.analysis_id,
        confirmed_feedback=feedback.confirmed_feedback_text,
        ai_inferred_reasons=feedback.ai_inferred_reasons,
        skill_gap_issues=feedback.skill_gap_issues,
        resume_issues=feedback.resume_issues,
        interview_issues=feedback.interview_issues,
        roadmap=roadmap,
        created_at=feedback.created_at,
        updated_at=feedback.updated_at,
    )
