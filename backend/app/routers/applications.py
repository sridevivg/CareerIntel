"""Applications router — job application tracking."""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.application import ApplicationCreateRequest, ApplicationResponse, ApplicationUpdateRequest
from app.services import application_service

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("", response_model=ApplicationResponse, status_code=201, summary="Track a new job application")
def create_application(
    data: ApplicationCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = application_service.create_application(db, current_user.id, data)
    return ApplicationResponse.model_validate(app)


@router.get("", response_model=List[ApplicationResponse], summary="List all job applications")
def list_applications(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    apps = application_service.list_applications(db, current_user.id)
    return [ApplicationResponse.model_validate(a) for a in apps]


@router.get("/{application_id}", response_model=ApplicationResponse, summary="Get application details")
def get_application(
    application_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = application_service.get_application(db, application_id, current_user.id)
    return ApplicationResponse.model_validate(app)


@router.put("/{application_id}", response_model=ApplicationResponse, summary="Update application status or notes")
def update_application(
    application_id: UUID,
    data: ApplicationUpdateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = application_service.update_application(db, application_id, current_user.id, data)
    return ApplicationResponse.model_validate(app)


@router.delete("/{application_id}", status_code=204, summary="Delete an application record")
def delete_application(
    application_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    application_service.delete_application(db, application_id, current_user.id)
