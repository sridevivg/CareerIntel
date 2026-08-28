"""Pydantic schemas for interview endpoints."""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class InterviewCreateRequest(BaseModel):
    resume_id: Optional[UUID] = None
    job_id: Optional[UUID] = None
    interview_type: str = Field(default="mixed", pattern="^(technical|behavioral|mixed)$")
    total_questions: int = Field(default=10, ge=5, le=20)


class AnswerSubmitRequest(BaseModel):
    question_id: UUID
    answer: str = Field(..., min_length=1, max_length=5000)


class NextQuestionResponse(BaseModel):
    question_id: UUID
    question: str
    question_number: int
    total_estimate: int
    category: Optional[str] = None
    difficulty: Optional[str] = None
    processing_status: str = "ready"   # ready | processing | completed


class QuestionEvaluation(BaseModel):
    question_id: UUID
    question: str
    candidate_answer: str
    score: Optional[int] = None
    strength: Optional[str] = None
    weakness: Optional[str] = None
    recommendation: Optional[str] = None


class InterviewResultsResponse(BaseModel):
    id: UUID
    status: str
    overall_score: Optional[int] = None
    technical_score: Optional[int] = None
    problem_solving_score: Optional[int] = None
    communication_score: Optional[int] = None
    completeness_score: Optional[int] = None
    jd_relevance_score: Optional[int] = None
    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    evaluation_summary: Optional[str] = None
    question_evaluations: List[QuestionEvaluation] = []
    completed_at: Optional[datetime] = None


class InterviewListResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    interview_type: str
    status: str
    overall_score: Optional[int] = None
    total_questions: int
    current_question_index: int
    created_at: datetime
