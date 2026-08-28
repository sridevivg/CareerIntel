"""Pydantic schemas for application tracking endpoints."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


APPLICATION_STATUSES = {"Applied", "Under Review", "Interview", "Selected", "Rejected"}


class ApplicationCreateRequest(BaseModel):
    job_id: Optional[UUID] = None
    company_name: Optional[str] = Field(None, max_length=255)
    job_title: Optional[str] = Field(None, max_length=255)
    status: str = Field(default="Applied")
    applied_date: Optional[datetime] = None
    notes: Optional[str] = None
    source: Optional[str] = Field(None, max_length=100)


class ApplicationUpdateRequest(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    source: Optional[str] = Field(None, max_length=100)


class ApplicationResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    job_id: Optional[UUID] = None
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    status: str
    applied_date: Optional[datetime] = None
    notes: Optional[str] = None
    source: Optional[str] = None
    created_at: datetime
    updated_at: datetime
