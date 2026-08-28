"""Interviews router — adaptive mock interview management."""
from typing import Dict, List
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.interview import (
    AnswerSubmitRequest,
    InterviewCreateRequest,
    InterviewListResponse,
    InterviewResultsResponse,
    NextQuestionResponse,
    QuestionEvaluation,
)
from app.services import interview_service

router = APIRouter(prefix="/interviews", tags=["Interviews"])


@router.post("", status_code=201, summary="Create a new adaptive mock interview session")
def create_interview(
    data: InterviewCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interview = interview_service.create_interview(db, current_user.id, data)
    # Return first question
    from app.models.interview import InterviewQuestion
    first_q = db.query(InterviewQuestion).filter(
        InterviewQuestion.interview_id == interview.id,
        InterviewQuestion.question_number == 1,
    ).first()

    return {
        "interview_id": str(interview.id),
        "status": interview.status,
        "interview_type": interview.interview_type,
        "total_questions": interview.total_questions,
        "first_question": {
            "question_id": str(first_q.id) if first_q else None,
            "question": first_q.question_text if first_q else None,
            "question_number": 1,
            "category": first_q.category if first_q else None,
            "difficulty": first_q.difficulty if first_q else None,
        } if first_q else None,
    }


@router.get("", response_model=List[InterviewListResponse], summary="List all interviews")
def list_interviews(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    interviews = interview_service.list_interviews(db, current_user.id)
    return [InterviewListResponse.model_validate(i) for i in interviews]


@router.get("/{interview_id}", summary="Get interview details")
def get_interview(
    interview_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interview = interview_service.get_interview(db, interview_id, current_user.id)
    from app.models.interview import InterviewQuestion
    pending_q = db.query(InterviewQuestion).filter(
        InterviewQuestion.interview_id == interview_id,
        InterviewQuestion.candidate_answer.is_(None),
    ).order_by(InterviewQuestion.question_number).first()
    return {
        "id": str(interview.id),
        "status": interview.status,
        "interview_type": interview.interview_type,
        "total_questions": interview.total_questions,
        "current_question_index": interview.current_question_index,
        "current_question": {
            "question_id": str(pending_q.id),
            "question": pending_q.question_text,
            "question_number": pending_q.question_number,
            "category": pending_q.category,
            "difficulty": pending_q.difficulty,
        } if pending_q else None,
    }


@router.post(
    "/{interview_id}/answer",
    summary="Submit an answer — backend will return the next adaptive question",
)
def submit_answer(
    interview_id: UUID,
    data: AnswerSubmitRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = interview_service.submit_answer(
        db, interview_id, current_user.id, data.question_id, data.answer
    )
    return result


@router.get("/{interview_id}/results", response_model=InterviewResultsResponse,
            summary="Get complete interview evaluation results")
def get_results(
    interview_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    results = interview_service.get_interview_results(db, interview_id, current_user.id)
    return InterviewResultsResponse(
        id=results["id"],
        status=results["status"],
        overall_score=results.get("overall_score"),
        technical_score=results.get("technical_score"),
        problem_solving_score=results.get("problem_solving_score"),
        communication_score=results.get("communication_score"),
        completeness_score=results.get("completeness_score"),
        jd_relevance_score=results.get("jd_relevance_score"),
        strengths=results.get("strengths"),
        weaknesses=results.get("weaknesses"),
        recommendations=results.get("recommendations"),
        evaluation_summary=results.get("evaluation_summary"),
        question_evaluations=[
            QuestionEvaluation(**qe) for qe in results.get("question_evaluations", [])
        ],
        completed_at=results.get("completed_at"),
    )
