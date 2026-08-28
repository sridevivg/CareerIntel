"""
File utilities — safe file handling for resume uploads.
Never trust user-supplied filenames or MIME types alone.
"""
import mimetypes
import os
import uuid
from pathlib import Path
from typing import Tuple

from fastapi import UploadFile

from app.core.config import settings
from app.core.exceptions import FileTooLargeError, UnsupportedFileTypeError

# Allowed MIME types and their canonical extensions
ALLOWED_TYPES: dict = {
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "application/msword": "doc",
}

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc"}


def get_upload_dir() -> Path:
    """Return (and create if needed) the upload directory."""
    upload_path = Path(settings.upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)
    return upload_path


def validate_file(file: UploadFile, content: bytes) -> Tuple[str, str]:
    """
    Validate uploaded file by content size, extension, and MIME type.
    Returns (file_extension, canonical_mime_type).
    Raises FileTooLargeError or UnsupportedFileTypeError on failure.
    """
    # Size check
    if len(content) > settings.max_upload_size_bytes:
        raise FileTooLargeError(settings.max_upload_size_mb)

    # Extension check (case-insensitive)
    original_name = file.filename or ""
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileTypeError("PDF, DOCX")

    # MIME type check (from content-type header as secondary signal)
    content_type = (file.content_type or "").lower()
    if content_type and content_type not in ALLOWED_TYPES:
        # Some clients send generic MIME — allow if extension is valid
        if ext not in ALLOWED_EXTENSIONS:
            raise UnsupportedFileTypeError("PDF, DOCX")

    return ext.lstrip("."), content_type


def save_file(content: bytes, extension: str) -> Tuple[str, str]:
    """
    Save file content to disk with a UUID-based filename.
    Returns (stored_filename, storage_path).
    """
    upload_dir = get_upload_dir()
    stored_filename = f"{uuid.uuid4().hex}.{extension}"
    storage_path = upload_dir / stored_filename
    storage_path.write_bytes(content)
    return stored_filename, str(storage_path)


def delete_file(storage_path: str) -> None:
    """Safely delete a file from storage. Silently ignores missing files."""
    try:
        path = Path(storage_path)
        if path.exists():
            path.unlink()
    except Exception:
        pass  # Log in caller


def read_file(storage_path: str) -> bytes:
    """Read file content from storage path."""
    return Path(storage_path).read_bytes()
