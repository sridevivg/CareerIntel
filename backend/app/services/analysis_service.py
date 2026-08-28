"""
Analysis service — orchestrates resume health, match, ATS, and skill gap analysis.
"""
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError, ValidationError
from app.models.analysis import ResumeAnalysis
from app.models.job import Job
from app.models.resume import Resume
from app.utils.score_utils import average_scores

logger = logging.getLogger(__name__)


def _check_ai():
    from app.core.config import settings
    if not settings.ai_enabled:
        from app.core.exceptions import AINotConfiguredError
        raise AINotConfiguredError()


def create_or_get_analysis(db: Session, user_id: UUID, resume_id: UUID, job_id: UUID) -> ResumeAnalysis:
    """
    Create a new analysis session for a resume/job pair.
    If one already exists, return it (allows re-analysis by running the full analysis again).
    """
    # Verify ownership
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume or str(resume.user_id) != str(user_id):
        raise NotFoundError("Resume", str(resume_id))

    job = db.query(Job).filter(Job.id == job_id).first()
    if not job or str(job.user_id) != str(user_id):
        raise NotFoundError("Job", str(job_id))

    if not resume.raw_text:
        raise ValidationError("Resume text not yet extracted. Please wait for processing to complete.")

    # Check for existing analysis
    existing = (
        db.query(ResumeAnalysis)
        .filter(
            ResumeAnalysis.user_id == user_id,
            ResumeAnalysis.resume_id == resume_id,
            ResumeAnalysis.job_id == job_id,
        )
        .first()
    )
    if existing:
        return existing

    analysis = ResumeAnalysis(
        user_id=user_id,
        resume_id=resume_id,
        job_id=job_id,
        status="pending",
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def run_full_analysis(db: Session, analysis_id: UUID, user_id: UUID) -> ResumeAnalysis:
    """
    Run complete analysis: resume health + match + ATS + skill gaps.
    """
    _check_ai()

    analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id).first()
    if not analysis:
        raise NotFoundError("Analysis", str(analysis_id))
    if str(analysis.user_id) != str(user_id):
        raise ForbiddenError()

    resume = db.query(Resume).filter(Resume.id == analysis.resume_id).first()
    job = db.query(Job).filter(Job.id == analysis.job_id).first()

    if not resume or not resume.raw_text:
        raise ValidationError("Resume text is not available.")

    resume_text = resume.raw_text
    jd_text = job.description if job else ""

    try:
        analysis.status = "processing"
        analysis.error_message = None
        db.commit()

        from app.ai.provider import get_ai_provider
        from app.ai.resume_analyzer import ResumeAnalyzerAI
        from app.ai.matcher import ResumeJDMatcherAI
        from app.ai.ats_analyzer import ATSAnalyzerAI
        from app.ai.skill_gap import SkillGapAI

        provider = get_ai_provider()

        # 1. Resume Health
        health_analyzer = ResumeAnalyzerAI(provider)
        health = health_analyzer.analyze_health(resume_text)
        analysis.resume_health_score = health.get("overall_score")
        analysis.resume_section_scores = health.get("section_scores")
        analysis.resume_good_sections = health.get("good_sections")
        analysis.resume_weak_sections = health.get("weak_sections")
        analysis.resume_missing_sections = health.get("missing_sections")
        analysis.resume_recommendations = health.get("recommendations")

        # 2. Match
        matcher = ResumeJDMatcherAI(provider)
        match = matcher.match(resume_text, jd_text)
        analysis.overall_match_score = match.get("overall_score")
        analysis.skill_match_score = match.get("skill_match")
        analysis.experience_match_score = match.get("experience_match")
        analysis.project_relevance_score = match.get("project_relevance")
        analysis.education_match_score = match.get("education_match")
        analysis.keyword_coverage_score = match.get("keyword_coverage")
        analysis.semantic_similarity_score = match.get("semantic_similarity")
        analysis.match_explanations = match.get("skill_breakdown")

        # 3. ATS
        ats_analyzer = ATSAnalyzerAI(provider)
        ats = ats_analyzer.analyze(resume_text, jd_text)
        analysis.ats_overall_score = ats.get("overall_score")
        analysis.ats_keyword_optimization = ats.get("keyword_optimization")
        analysis.ats_structure_score = ats.get("structure")
        analysis.ats_formatting_score = ats.get("formatting")
        analysis.ats_section_completeness = ats.get("section_completeness")
        analysis.ats_job_relevance = ats.get("job_relevance")
        analysis.ats_achievement_quality = ats.get("achievement_quality")
        analysis.ats_working_well = ats.get("working_well")
        analysis.ats_issues = ats.get("issues")
        analysis.ats_recommendations = ats.get("recommendations")

        # 4. Skill Gaps
        skill_analyzer = SkillGapAI(provider)
        gaps = skill_analyzer.analyze(resume_text, jd_text)
        analysis.skill_gaps = gaps.get("skill_gaps")

        analysis.status = "done"

    except Exception as e:
        logger.error(f"Full analysis failed for {analysis_id}: {e}")
        analysis.status = "failed"
        analysis.error_message = str(e)[:500]
    finally:
        db.commit()
        db.refresh(analysis)

    return analysis


def get_analysis(db: Session, analysis_id: UUID, user_id: UUID) -> ResumeAnalysis:
    """Return an analysis record, enforcing ownership."""
    analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id).first()
    if not analysis:
        raise NotFoundError("Analysis", str(analysis_id))
    if str(analysis.user_id) != str(user_id):
        raise ForbiddenError()
    return analysis


def list_analyses(db: Session, user_id: UUID):
    return (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == user_id)
        .order_by(ResumeAnalysis.created_at.desc())
        .all()
    )
