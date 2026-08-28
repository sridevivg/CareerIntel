"""Jobs router — create, list, view, update, delete job descriptions."""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.job import JobCreateRequest, JobListResponse, JobResponse, JobUpdateRequest
from app.services import job_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("", response_model=JobResponse, status_code=201, summary="Create a new job description")
def create_job(
    data: JobCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = job_service.create_job(db, current_user.id, data)
    return JobResponse.model_validate(job)


@router.get("", response_model=List[JobListResponse], summary="List all saved job descriptions")
def list_jobs(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    jobs = job_service.list_jobs(db, current_user.id)
    return [JobListResponse.model_validate(j) for j in jobs]


@router.get("/{job_id}", response_model=JobResponse, summary="Get a specific job description")
def get_job(
    job_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = job_service.get_job(db, job_id, current_user.id)
    return JobResponse.model_validate(job)


@router.put("/{job_id}", response_model=JobResponse, summary="Update a job description")
def update_job(
    job_id: UUID,
    data: JobUpdateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = job_service.update_job(db, job_id, current_user.id, data)
    return JobResponse.model_validate(job)


@router.delete("/{job_id}", status_code=204, summary="Delete a job description")
def delete_job(
    job_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job_service.delete_job(db, job_id, current_user.id)
