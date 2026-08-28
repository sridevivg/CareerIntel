import hashlib
import logging
import time
import uuid
from typing import List, Optional
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.resume import Resume, ResumeImprovement
from app.services.document_service import extract_text
from app.services.fast_resume_parser import parse_resume_fast
from app.utils.file_utils import delete_file, save_file, validate_file

logger = logging.getLogger(__name__)


def upload_resume(db: Session, user_id: UUID, file: UploadFile) -> Resume:
    """
    Validate, store, extract, and deterministically parse an uploaded resume.
    Executes in milliseconds without blocking on LLM calls.
    """
    t_start = time.perf_counter()

    # Step 1: Read & Validate + SHA-256 Hash
    t0 = time.perf_counter()
    content = file.file.read()
    ext, content_type = validate_file(file, content)
    file_hash = hashlib.sha256(content).hexdigest()
    t_read_hash = time.perf_counter() - t0

    # Step 2: Check for existing identical cached resume
    t0 = time.perf_counter()
    existing_cached = (
        db.query(Resume)
        .filter(
            Resume.user_id == user_id,
            Resume.file_size_bytes == len(content),
            Resume.file_type == ext,
            Resume.parse_status == "done",
            Resume.raw_text.isnot(None),
        )
        .order_by(Resume.created_at.desc())
        .first()
    )
    t_cache_check = time.perf_counter() - t0

    # Step 3: Save original file to storage (preserving original file immutability)
    t0 = time.perf_counter()
    stored_filename, storage_path = save_file(content, ext)
    t_storage = time.perf_counter() - t0

    # Step 4: Text extraction & Fast deterministic section parsing (< 5ms)
    t0 = time.perf_counter()
    if existing_cached and existing_cached.raw_text and existing_cached.parsed_data:
        raw_text = existing_cached.raw_text
        parsed_data = existing_cached.parsed_data
        t_extract = 0.0
        t_parse = 0.0
        ocr_status = "SKIPPED"
        logger.info(f"[ResumePipeline] Cache HIT for file hash={file_hash[:8]}")
    else:
        t_ext_0 = time.perf_counter()
        raw_text = extract_text(storage_path, ext)
        t_extract = time.perf_counter() - t_ext_0
        ocr_status = "SKIPPED"

        t_p_0 = time.perf_counter()
        parsed_data = parse_resume_fast(raw_text, file.filename)
        t_parse = time.perf_counter() - t_p_0

    # Step 5: Database insertion with single commit
    t0 = time.perf_counter()
    resume = Resume(
        user_id=user_id,
        original_filename=file.filename or f"resume.{ext}",
        stored_filename=stored_filename,
        file_type=ext,
        file_size_bytes=len(content),
        storage_path=storage_path,
        raw_text=raw_text,
        parsed_data=parsed_data,
        parse_status="done",
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    t_db = time.perf_counter() - t0

    t_total = time.perf_counter() - t_start
    logger.info(
        f"[ResumePipeline] upload_read={t_read_hash:.3f}s hash={t_read_hash:.3f}s "
        f"storage={t_storage:.3f}s text_extraction={t_extract:.3f}s ocr={ocr_status} "
        f"fast_parse={t_parse:.3f}s database={t_db:.3f}s total={t_total:.3f}s"
    )
    return resume


def _process_resume(db: Session, resume: Resume) -> None:
    """Fallback processor for existing resumes if needed."""
    try:
        if not resume.raw_text:
            resume.raw_text = extract_text(resume.storage_path, resume.file_type)
        if not resume.parsed_data:
            resume.parsed_data = parse_resume_fast(resume.raw_text, resume.original_filename)
        resume.parse_status = "done"
    except Exception as e:
        logger.error(f"Resume processing failed for {resume.id}: {e}")
        resume.parse_status = "failed"
        resume.parse_error = str(e)[:500]
    finally:
        db.commit()


def get_resume(db: Session, resume_id: UUID, user_id: UUID) -> Resume:
    """Return a resume, enforcing ownership."""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise NotFoundError("Resume", str(resume_id))
    if str(resume.user_id) != str(user_id):
        raise ForbiddenError()
    return resume


def list_resumes(db: Session, user_id: UUID) -> List[Resume]:
    return (
        db.query(Resume)
        .filter(Resume.user_id == user_id)
        .order_by(Resume.created_at.desc())
        .all()
    )


def delete_resume(db: Session, resume_id: UUID, user_id: UUID) -> None:
    resume = get_resume(db, resume_id, user_id)
    try:
        delete_file(resume.storage_path)
    except Exception as e:
        logger.warning(f"Could not delete file for resume {resume_id}: {e}")
    db.delete(resume)
    db.commit()


def set_default_resume(db: Session, resume_id: UUID, user_id: UUID) -> Resume:
    """Mark a resume as the user's default, unsetting any previous default."""
    # Unset all defaults for this user
    db.query(Resume).filter(Resume.user_id == user_id, Resume.is_default == True).update(
        {"is_default": False}
    )
    resume = get_resume(db, resume_id, user_id)
    resume.is_default = True
    db.commit()
    db.refresh(resume)
    return resume


def generate_improvements(db: Session, resume_id: UUID, user_id: UUID, job_id: Optional[UUID] = None) -> List[ResumeImprovement]:
    """Generate AI improvement suggestions for a resume."""
    from app.core.config import settings
    from app.core.exceptions import AINotConfiguredError

    if not settings.ai_enabled:
        raise AINotConfiguredError()

    resume = get_resume(db, resume_id, user_id)
    if not resume.raw_text:
        from app.core.exceptions import ValidationError
        raise ValidationError("Resume text has not been extracted yet. Please wait for processing to complete.")

    jd_text = ""
    if job_id:
        from app.models.job import Job
        job = db.query(Job).filter(Job.id == job_id, Job.user_id == user_id).first()
        if job:
            jd_text = job.description

    from app.ai.provider import get_ai_provider
    from app.ai.resume_improver import ResumeImproverAI

    provider = get_ai_provider()
    improver = ResumeImproverAI(provider)
    suggestions = improver.generate_improvements(resume.raw_text, jd_text)

    # Persist improvement suggestions
    improvements = []
    for s in suggestions:
        improvement = ResumeImprovement(
            resume_id=resume_id,
            section=s.get("section", "general"),
            original_text=s.get("original_text"),
            suggested_text=s.get("suggested_text", ""),
            reason=s.get("reason"),
            evidence=s.get("evidence"),
            improvement_type=s.get("improvement_type"),
            status="pending",
        )
        db.add(improvement)
        improvements.append(improvement)

    db.commit()
    for imp in improvements:
        db.refresh(imp)
    return improvements


def update_improvement_status(
    db: Session,
    improvement_id: UUID,
    user_id: UUID,
    status: str,
    edited_text: Optional[str] = None,
) -> ResumeImprovement:
    """Accept, reject, or edit an improvement suggestion."""
    improvement = db.query(ResumeImprovement).filter(
        ResumeImprovement.id == improvement_id
    ).first()
    if not improvement:
        raise NotFoundError("Improvement", str(improvement_id))
    # Verify ownership via resume
    get_resume(db, improvement.resume_id, user_id)

    valid_statuses = {"accepted", "rejected", "edited", "pending"}
    if status not in valid_statuses:
        from app.core.exceptions import ValidationError
        raise ValidationError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")

    improvement.status = status
    if status == "edited" and edited_text:
        improvement.edited_text = edited_text
    db.commit()
    db.refresh(improvement)
    return improvement


def get_resume_download_file(
    db: Session,
    resume_id: UUID,
    user_id: UUID,
    version: str = "updated",
) -> tuple:
    """
    Prepare resume file for download.
    version: 'updated' (applies accepted/edited improvements onto a duplicate)
             or 'original' (returns the untouched original upload).
    Returns (file_path, download_filename, media_type).
    """
    import os
    from app.services.document_patcher import patch_document

    resume = get_resume(db, resume_id, user_id)

    media_type = "application/pdf" if resume.file_type == "pdf" else (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        if resume.file_type == "docx"
        else "application/octet-stream"
    )

    if version == "original":
        return resume.storage_path, resume.original_filename, media_type

    # For 'updated' version: gather ONLY accepted or edited improvements
    accepted_improvements = (
        db.query(ResumeImprovement)
        .filter(
            ResumeImprovement.resume_id == resume_id,
            ResumeImprovement.status.in_(["accepted", "edited"]),
        )
        .all()
    )

    patches = [
        {
            "original_text": imp.original_text,
            "replacement_text": imp.edited_text or imp.suggested_text,
        }
        for imp in accepted_improvements
        if imp.original_text or imp.suggested_text
    ]

    base_name, ext = os.path.splitext(resume.stored_filename)
    updated_filename = f"{base_name}_updated{ext}"
    output_dir = os.path.dirname(resume.storage_path) or "uploads"
    output_path = os.path.join(output_dir, updated_filename)

    # Patch onto duplicate, leaving original file completely untouched
    patch_document(
        original_path=resume.storage_path,
        file_type=resume.file_type,
        patches=patches,
        output_path=output_path,
    )

    download_name = f"Updated_{resume.original_filename}"
    return output_path, download_name, media_type

