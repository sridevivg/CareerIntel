"""
Application service — job application tracking with status management.
"""
import logging
from typing import List
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError, ValidationError
from app.models.application import Application
from app.schemas.application import ApplicationCreateRequest, ApplicationUpdateRequest
from app.utils.validators import validate_application_status

logger = logging.getLogger(__name__)


def create_application(db: Session, user_id: UUID, data: ApplicationCreateRequest) -> Application:
    error = validate_application_status(data.status)
    if error:
        raise ValidationError(error)

    # If job_id provided, denormalize company/title from job
    company_name = data.company_name
    job_title = data.job_title
    if data.job_id:
        from app.models.job import Job
        job = db.query(Job).filter(Job.id == data.job_id, Job.user_id == user_id).first()
        if job:
            company_name = company_name or job.company
            job_title = job_title or job.job_title

    application = Application(
        user_id=user_id,
        job_id=data.job_id,
        company_name=company_name,
        job_title=job_title,
        status=data.status,
        applied_date=data.applied_date,
        notes=data.notes,
        source=data.source,
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


def get_application(db: Session, application_id: UUID, user_id: UUID) -> Application:
    app = db.query(Application).filter(Application.id == application_id).first()
    if not app:
        raise NotFoundError("Application", str(application_id))
    if str(app.user_id) != str(user_id):
        raise ForbiddenError()
    return app


def list_applications(db: Session, user_id: UUID) -> List[Application]:
    return (
        db.query(Application)
        .filter(Application.user_id == user_id)
        .order_by(Application.created_at.desc())
        .all()
    )


def update_application(
    db: Session, application_id: UUID, user_id: UUID, data: ApplicationUpdateRequest
) -> Application:
    app = get_application(db, application_id, user_id)
    if data.status is not None:
        error = validate_application_status(data.status)
        if error:
            raise ValidationError(error)
        app.status = data.status
    if data.notes is not None:
        app.notes = data.notes
    if data.source is not None:
        app.source = data.source
    db.commit()
    db.refresh(app)
    return app


def delete_application(db: Session, application_id: UUID, user_id: UUID) -> None:
    app = get_application(db, application_id, user_id)
    db.delete(app)
    db.commit()
