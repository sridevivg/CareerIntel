"""
Feedback service — rejection intelligence and improvement roadmap.
Strictly separates confirmed employer feedback from AI inference.
"""
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.analysis import ResumeAnalysis
from app.models.application import Application
from app.models.feedback import Feedback
from app.models.interview import Interview
from app.models.job import Job
from app.models.resume import Resume

logger = logging.getLogger(__name__)


def create_feedback(
    db: Session,
    user_id: UUID,
    application_id: Optional[UUID] = None,
    analysis_id: Optional[UUID] = None,
    confirmed_feedback_text: Optional[str] = None,
) -> Feedback:
    """
    Generate rejection intelligence feedback.
    Confirmed text (if any) comes from the user — AI inference is clearly labeled.
    """
    from app.core.config import settings
    if not settings.ai_enabled:
        from app.core.exceptions import AINotConfiguredError
        raise AINotConfiguredError()

    # Validate ownership
    application = None
    if application_id:
        application = db.query(Application).filter(Application.id == application_id).first()
        if not application or str(application.user_id) != str(user_id):
            raise NotFoundError("Application", str(application_id))

    analysis = None
    if analysis_id:
        analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id).first()
        if not analysis or str(analysis.user_id) != str(user_id):
            raise NotFoundError("Analysis", str(analysis_id))

    # Gather context data for AI inference
    if not analysis and application and application.job_id:
        analysis = (
            db.query(ResumeAnalysis)
            .filter(ResumeAnalysis.user_id == user_id, ResumeAnalysis.job_id == application.job_id)
            .order_by(ResumeAnalysis.created_at.desc())
            .first()
        )

    if not analysis:
        analysis = (
            db.query(ResumeAnalysis)
            .filter(ResumeAnalysis.user_id == user_id)
            .order_by(ResumeAnalysis.created_at.desc())
            .first()
        )

    resume_text = ""
    jd_text = ""
    match_score = None
    interview_score = None
    status = application.status if application else "Rejected"

    if analysis:
        resume = db.query(Resume).filter(Resume.id == analysis.resume_id).first()
        if resume:
            resume_text = resume.raw_text or ""
        job = db.query(Job).filter(Job.id == analysis.job_id).first()
        if job:
            jd_text = job.description or ""
        match_score = analysis.overall_match_score
    else:
        # Fallback to user's default resume & first job if no analysis exists
        resume = db.query(Resume).filter(Resume.user_id == user_id).first()
        if resume:
            resume_text = resume.raw_text or ""
        job = db.query(Job).filter(Job.user_id == user_id).first()
        if job:
            jd_text = job.description or ""

    # Get latest interview score if available
    job_id = analysis.job_id if analysis else (application.job_id if application else None)
    if job_id:
        latest_interview = db.query(Interview).filter(
            Interview.user_id == user_id,
            Interview.job_id == job_id,
            Interview.status == "completed",
        ).order_by(Interview.completed_at.desc()).first()
        if latest_interview:
            interview_score = latest_interview.overall_score

    # Clean confirmed_feedback_text (empty string to None)
    clean_confirmed = (confirmed_feedback_text or "").strip() or None

    if not resume_text and not jd_text:
        from app.core.exceptions import ValidationError
        raise ValidationError("A resume and target job description are required to generate rejection intelligence.")

    logger.info(
        f"Generating rejection intelligence: analysis_id={analysis_id}, application_id={application_id}, "
        f"resume_found={bool(resume_text)}, job_found={bool(jd_text)}, "
        f"resume_text_len={len(resume_text)}, jd_text_len={len(jd_text)}, "
        f"employer_feedback_present={bool(clean_confirmed)}"
    )

    from app.ai.provider import get_ai_provider
    from app.ai.feedback_analyzer import FeedbackAnalyzerAI

    provider = get_ai_provider()
    analyzer = FeedbackAnalyzerAI(provider)
    ai_result = analyzer.analyze(
        resume_text=resume_text,
        jd_text=jd_text,
        status=status,
        confirmed_feedback=clean_confirmed,
        match_score=match_score,
        interview_score=interview_score,
    )

    # Generate roadmap
    roadmap_data = None
    try:
        from app.ai.roadmap_generator import RoadmapGeneratorAI
        roadmap_gen = RoadmapGeneratorAI(provider)
        roadmap_result = roadmap_gen.generate(
            confirmed_feedback=clean_confirmed,
            resume_score=analysis.resume_health_score if analysis else None,
            match_score=match_score,
            skill_score=analysis.skill_match_score if analysis else None,
            interview_score=interview_score,
            critical_gaps=_get_critical_gaps(analysis),
            resume_issues=analysis.resume_recommendations if analysis else None,
            ats_issues=analysis.ats_issues if analysis else None,
        )
        roadmap_data = roadmap_result.get("roadmap")
    except Exception as e:
        logger.warning(f"Roadmap generation failed: {e}")

    feedback = Feedback(
        user_id=user_id,
        application_id=application_id,
        analysis_id=analysis_id,
        confirmed_feedback_text=clean_confirmed,
        ai_inferred_reasons=ai_result.get("ai_inferred_reasons"),
        skill_gap_issues=ai_result.get("skill_gaps"),
        resume_issues=ai_result.get("resume_issues"),
        interview_issues=ai_result.get("interview_issues"),
        roadmap=roadmap_data,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return feedback


def get_feedback(db: Session, feedback_id: UUID, user_id: UUID) -> Feedback:
    feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not feedback:
        raise NotFoundError("Feedback", str(feedback_id))
    if str(feedback.user_id) != str(user_id):
        raise ForbiddenError()
    return feedback


def _get_critical_gaps(analysis: Optional[ResumeAnalysis]) -> list:
    if not analysis or not analysis.skill_gaps:
        return []
    return [
        g.get("skill", "")
        for g in analysis.skill_gaps
        if g.get("status") == "critical"
    ]
