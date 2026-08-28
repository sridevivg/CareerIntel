"""Pydantic schemas for job description endpoints."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class JobCreateRequest(BaseModel):
    job_title: str = Field(..., min_length=1, max_length=255)
    company: Optional[str] = Field(None, max_length=255)
    description: str = Field(..., min_length=10)
    location: Optional[str] = Field(None, max_length=255)
    employment_type: Optional[str] = Field(None, max_length=100)


class JobUpdateRequest(BaseModel):
    job_title: Optional[str] = Field(None, min_length=1, max_length=255)
    company: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    location: Optional[str] = Field(None, max_length=255)
    employment_type: Optional[str] = Field(None, max_length=100)


class JobResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    job_title: str
    company: Optional[str] = None
    description: str
    location: Optional[str] = None
    employment_type: Optional[str] = None
    parsed_requirements: Optional[Dict[str, Any]] = None
    parse_status: str
    created_at: datetime
    updated_at: datetime


class JobListResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    job_title: str
    company: Optional[str] = None
    location: Optional[str] = None
    parse_status: str
    created_at: datetime
