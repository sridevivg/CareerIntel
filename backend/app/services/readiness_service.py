"""
Readiness service — career readiness composite score.
NOT a hiring probability. Measures candidate preparedness only.
"""
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.analysis import ReadinessScore, ResumeAnalysis
from app.models.interview import Interview
from app.utils.score_utils import average_scores, readiness_label

logger = logging.getLogger(__name__)


def calculate_readiness(
    db: Session,
    user_id: UUID,
    analysis_id: Optional[UUID] = None,
    interview_id: Optional[UUID] = None,
) -> ReadinessScore:
    """
    Calculate career readiness composite score.
    Uses available data — missing components are excluded from average.
    NOTE: This is NOT a hiring probability.
    """
    resume_score = None
    match_score = None
    skill_score = None
    interview_score = None

    analysis = None
    if analysis_id:
        analysis = db.query(ResumeAnalysis).filter(
            ResumeAnalysis.id == analysis_id,
            ResumeAnalysis.user_id == user_id,
        ).first()
        if analysis and analysis.status == "done":
            resume_score = analysis.resume_health_score
            match_score = analysis.overall_match_score
            # Skill score from average of skill_match and gaps
            skill_score = analysis.skill_match_score

    if interview_id:
        interview = db.query(Interview).filter(
            Interview.id == interview_id,
            Interview.user_id == user_id,
        ).first()
        if interview and interview.overall_score:
            interview_score = interview.overall_score

    overall = average_scores(
        [resume_score, match_score, skill_score, interview_score],
        weights=[0.25, 0.35, 0.25, 0.15],
    )
    label = readiness_label(overall)

    readiness = ReadinessScore(
        user_id=user_id,
        analysis_id=analysis_id,
        resume_score=resume_score,
        match_score=match_score,
        skill_score=skill_score,
        interview_score=interview_score,
        overall_score=overall,
        label=label,
    )
    db.add(readiness)
    db.commit()
    db.refresh(readiness)
    return readiness
