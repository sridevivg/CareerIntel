"""
Job service — CRUD for job descriptions with AI-powered requirement extraction.
"""
import logging
from typing import List
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.job import Job
from app.schemas.job import JobCreateRequest, JobUpdateRequest

logger = logging.getLogger(__name__)


def create_job(db: Session, user_id: UUID, data: JobCreateRequest) -> Job:
    """Create a new job description and trigger AI parsing."""
    job = Job(
        user_id=user_id,
        job_title=data.job_title.strip(),
        company=data.company.strip() if data.company else None,
        description=data.description.strip(),
        location=data.location.strip() if data.location else None,
        employment_type=data.employment_type,
        parse_status="pending",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    # Trigger AI JD analysis synchronously
    _parse_job(db, job)
    return job


def _parse_job(db: Session, job: Job) -> None:
    """Parse job description with AI to extract structured requirements."""
    try:
        from app.core.config import settings
        if not settings.ai_enabled:
            job.parse_status = "skipped"
            db.commit()
            return

        job.parse_status = "processing"
        db.commit()

        from app.ai.provider import get_ai_provider
        from app.ai.jd_analyzer import JDAnalyzerAI
        provider = get_ai_provider()
        analyzer = JDAnalyzerAI(provider)
        requirements = analyzer.analyze(job.description)
        job.parsed_requirements = requirements
        job.parse_status = "done"
    except Exception as e:
        logger.error(f"Job parsing failed for {job.id}: {e}")
        job.parse_status = "failed"
    finally:
        db.commit()


def get_job(db: Session, job_id: UUID, user_id: UUID) -> Job:
    """Return a job, enforcing ownership."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise NotFoundError("Job", str(job_id))
    if str(job.user_id) != str(user_id):
        raise ForbiddenError()
    return job


def list_jobs(db: Session, user_id: UUID) -> List[Job]:
    return (
        db.query(Job)
        .filter(Job.user_id == user_id)
        .order_by(Job.created_at.desc())
        .all()
    )


def update_job(db: Session, job_id: UUID, user_id: UUID, data: JobUpdateRequest) -> Job:
    job = get_job(db, job_id, user_id)
    if data.job_title is not None:
        job.job_title = data.job_title.strip()
    if data.company is not None:
        job.company = data.company.strip()
    if data.description is not None:
        job.description = data.description.strip()
        # Re-parse if description changed
        _parse_job(db, job)
    if data.location is not None:
        job.location = data.location.strip()
    if data.employment_type is not None:
        job.employment_type = data.employment_type
    db.commit()
    db.refresh(job)
    return job


def delete_job(db: Session, job_id: UUID, user_id: UUID) -> None:
    job = get_job(db, job_id, user_id)
    db.delete(job)
    db.commit()
