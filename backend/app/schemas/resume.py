"""Pydantic schemas for resume endpoints."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel


class ResumeResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    original_filename: str
    file_type: str
    file_size_bytes: int
    title: Optional[str] = None
    is_default: bool
    parse_status: str
    parsed_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class ResumeListResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    original_filename: str
    file_type: str
    file_size_bytes: int
    title: Optional[str] = None
    is_default: bool
    parse_status: str
    created_at: datetime


class ResumeUpdateRequest(BaseModel):
    title: Optional[str] = None


class ImprovementStatusUpdate(BaseModel):
    status: str       # accepted | rejected | edited
    edited_text: Optional[str] = None


class ImprovementResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    resume_id: UUID
    section: str
    original_text: Optional[str] = None
    suggested_text: str
    reason: Optional[str] = None
    evidence: Optional[str] = None
    improvement_type: Optional[str] = None
    status: str
    edited_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime
