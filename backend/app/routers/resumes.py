"""Resumes router — upload, list, view, delete, default, improvements."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.resume import ImprovementResponse, ImprovementStatusUpdate, ResumeListResponse, ResumeResponse
from app.services import resume_service

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.post("/upload", response_model=ResumeResponse, status_code=201, summary="Upload a resume (PDF or DOCX)")
def upload_resume(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = resume_service.upload_resume(db, current_user.id, file)
    return ResumeResponse.model_validate(resume)


@router.get("", response_model=List[ResumeListResponse], summary="List all resumes for the current user")
def list_resumes(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    resumes = resume_service.list_resumes(db, current_user.id)
    return [ResumeListResponse.model_validate(r) for r in resumes]


@router.get("/{resume_id}", response_model=ResumeResponse, summary="Get a specific resume")
def get_resume(
    resume_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = resume_service.get_resume(db, resume_id, current_user.id)
    return ResumeResponse.model_validate(resume)


@router.delete("/{resume_id}", status_code=204, summary="Delete a resume")
def delete_resume(
    resume_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume_service.delete_resume(db, resume_id, current_user.id)


@router.put("/{resume_id}/default", response_model=ResumeResponse, summary="Set a resume as the default")
def set_default(
    resume_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = resume_service.set_default_resume(db, resume_id, current_user.id)
    return ResumeResponse.model_validate(resume)


@router.post(
    "/{resume_id}/improvements",
    response_model=List[ImprovementResponse],
    status_code=201,
    summary="Generate AI improvement suggestions for a resume",
)
def generate_improvements(
    resume_id: UUID,
    job_id: Optional[UUID] = Query(None, description="Optional job ID for targeted improvements"),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    improvements = resume_service.generate_improvements(db, resume_id, current_user.id, job_id)
    return [ImprovementResponse.model_validate(i) for i in improvements]


@router.patch(
    "/{resume_id}/improvements/{improvement_id}",
    response_model=ImprovementResponse,
    summary="Accept, edit, or reject an improvement suggestion",
)
def update_improvement(
    resume_id: UUID,
    improvement_id: UUID,
    data: ImprovementStatusUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    improvement = resume_service.update_improvement_status(
        db, improvement_id, current_user.id, data.status, data.edited_text
    )
    return ImprovementResponse.model_validate(improvement)


@router.get(
    "/{resume_id}/download",
    summary="Download resume file (updated duplicate with accepted patches or untouched original)",
)
def download_resume(
    resume_id: UUID,
    version: str = Query("updated", description="Version to download: 'updated' or 'original'"),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from fastapi.responses import FileResponse
    file_path, filename, media_type = resume_service.get_resume_download_file(
        db, resume_id, current_user.id, version=version
    )
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type=media_type,
    )


@router.get(
    "/{resume_id}/download-original",
    summary="Download untouched original uploaded resume file",
)
def download_original_resume(
    resume_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from fastapi.responses import FileResponse
    file_path, filename, media_type = resume_service.get_resume_download_file(
        db, resume_id, current_user.id, version="original"
    )
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type=media_type,
    )


@router.get(
    "/{resume_id}/download-updated",
    summary="Download updated duplicate resume file with only accepted improvements applied",
)
def download_updated_resume(
    resume_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from fastapi.responses import FileResponse
    file_path, filename, media_type = resume_service.get_resume_download_file(
        db, resume_id, current_user.id, version="updated"
    )
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type=media_type,
    )

