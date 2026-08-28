"""
Interview service — adaptive mock interview management.
The backend controls question flow; the frontend only submits answers.
"""
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError, ValidationError
from app.models.interview import Interview, InterviewQuestion
from app.models.job import Job
from app.models.resume import Resume
from app.schemas.interview import InterviewCreateRequest

logger = logging.getLogger(__name__)


def create_interview(db: Session, user_id: UUID, data: InterviewCreateRequest) -> Interview:
    """Create a new interview session and generate the first question."""
    from app.core.config import settings
    if not settings.ai_enabled:
        from app.core.exceptions import AINotConfiguredError
        raise AINotConfiguredError()

    # Verify resume ownership if provided
    resume_text = ""
    if data.resume_id:
        resume = db.query(Resume).filter(Resume.id == data.resume_id).first()
        if not resume or str(resume.user_id) != str(user_id):
            raise NotFoundError("Resume", str(data.resume_id))
        resume_text = resume.raw_text or ""

    jd_text = ""
    if data.job_id:
        job = db.query(Job).filter(Job.id == data.job_id).first()
        if not job or str(job.user_id) != str(user_id):
            raise NotFoundError("Job", str(data.job_id))
        jd_text = job.description

    interview = Interview(
        user_id=user_id,
        resume_id=data.resume_id,
        job_id=data.job_id,
        interview_type=data.interview_type,
        total_questions=data.total_questions,
        status="in_progress",
        current_question_index=0,
        started_at=datetime.utcnow(),
        context={},
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)

    # Generate first question
    _generate_next_question(db, interview, resume_text, jd_text, qa_history=[])
    return interview


def submit_answer(
    db: Session,
    interview_id: UUID,
    user_id: UUID,
    question_id: UUID,
    answer: str,
) -> Dict[str, Any]:
    """
    Store an answer and return the next question (or completion signal).
    Backend controls question sequencing.
    """
    interview = _get_interview(db, interview_id, user_id)

    if interview.status == "completed":
        raise ValidationError("This interview is already completed.")

    # Find the question
    question = db.query(InterviewQuestion).filter(
        InterviewQuestion.id == question_id,
        InterviewQuestion.interview_id == interview_id,
    ).first()
    if not question:
        raise NotFoundError("Question", str(question_id))

    # Store answer
    question.candidate_answer = answer.strip()
    question.answered_at = datetime.utcnow()
    interview.current_question_index += 1
    db.commit()

    # Check if interview is complete
    answered_count = interview.current_question_index
    if answered_count >= interview.total_questions:
        interview.status = "completed"
        interview.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(interview)

        # Trigger evaluation
        _evaluate_interview(db, interview)
        return {"status": "completed", "message": "Interview completed. Results are being processed."}

    # Get Q&A history for adaptation
    resume_text, jd_text = _get_resume_jd_text(db, interview)
    qa_history = _build_qa_history(db, interview_id)

    # Generate next adaptive question
    next_q = _generate_next_question(db, interview, resume_text, jd_text, qa_history)
    return {
        "question_id": str(next_q.id),
        "question": next_q.question_text,
        "question_number": next_q.question_number,
        "total_estimate": interview.total_questions,
        "category": next_q.category,
        "difficulty": next_q.difficulty,
        "processing_status": "ready",
    }


def _generate_next_question(
    db: Session,
    interview: Interview,
    resume_text: str,
    jd_text: str,
    qa_history: List[Dict],
) -> InterviewQuestion:
    from app.ai.provider import get_ai_provider
    from app.ai.interviewer import InterviewerAI

    provider = get_ai_provider()
    interviewer = InterviewerAI(provider)

    question_number = len(db.query(InterviewQuestion).filter(
        InterviewQuestion.interview_id == interview.id
    ).all()) + 1

    if question_number == 1:
        q_data = interviewer.generate_first_question(
            interview_type=interview.interview_type,
            total_questions=interview.total_questions,
            resume_text=resume_text,
            jd_text=jd_text,
        )
    else:
        prev_questions = db.query(InterviewQuestion).filter(
            InterviewQuestion.interview_id == interview.id
        ).order_by(InterviewQuestion.question_number.desc()).first()
        prev_category = prev_questions.category if prev_questions else None

        q_data = interviewer.generate_next_question(
            interview_type=interview.interview_type,
            question_number=question_number,
            total_questions=interview.total_questions,
            prev_category=prev_category,
            qa_history=qa_history,
            jd_text=jd_text,
        )

    question = InterviewQuestion(
        interview_id=interview.id,
        question_number=question_number,
        question_text=q_data.get("question_text", "Tell me about yourself."),
        category=q_data.get("category"),
        difficulty=q_data.get("difficulty"),
        expected_themes=q_data.get("expected_themes"),
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


def _evaluate_interview(db: Session, interview: Interview) -> None:
    """Evaluate all answers after interview completion."""
    try:
        from app.ai.provider import get_ai_provider
        from app.ai.interview_evaluator import InterviewEvaluatorAI

        _, jd_text = _get_resume_jd_text(db, interview)
        provider = get_ai_provider()
        evaluator = InterviewEvaluatorAI(provider)

        questions = db.query(InterviewQuestion).filter(
            InterviewQuestion.interview_id == interview.id
        ).order_by(InterviewQuestion.question_number).all()

        questions_data = [
            {
                "id": str(q.id),
                "question_text": q.question_text,
                "category": q.category,
                "expected_themes": q.expected_themes,
                "candidate_answer": q.candidate_answer,
            }
            for q in questions
        ]

        result = evaluator.evaluate(
            interview_type=interview.interview_type,
            jd_text=jd_text,
            questions=questions_data,
        )

        # Store overall scores
        interview.overall_score = result.get("overall_score")
        interview.technical_score = result.get("technical_score")
        interview.problem_solving_score = result.get("problem_solving_score")
        interview.communication_score = result.get("communication_score")
        interview.completeness_score = result.get("completeness_score")
        interview.jd_relevance_score = result.get("jd_relevance_score")
        interview.strengths = result.get("strengths")
        interview.weaknesses = result.get("weaknesses")
        interview.recommendations = result.get("recommendations")
        interview.evaluation_summary = result.get("evaluation_summary")

        # Update per-question evaluations
        q_evals = {qe["question_id"]: qe for qe in result.get("question_evaluations", [])}
        for q in questions:
            q_eval = q_evals.get(str(q.id))
            if q_eval:
                q.score = q_eval.get("score")
                q.strength = q_eval.get("strength")
                q.weakness = q_eval.get("weakness")
                q.recommendation = q_eval.get("recommendation")

        db.commit()
    except Exception as e:
        logger.error(f"Interview evaluation failed for {interview.id}: {e}")


def _get_interview(db: Session, interview_id: UUID, user_id: UUID) -> Interview:
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise NotFoundError("Interview", str(interview_id))
    if str(interview.user_id) != str(user_id):
        raise ForbiddenError()
    return interview


def _get_resume_jd_text(db: Session, interview: Interview):
    resume_text = ""
    jd_text = ""
    if interview.resume_id:
        resume = db.query(Resume).filter(Resume.id == interview.resume_id).first()
        resume_text = resume.raw_text or "" if resume else ""
    if interview.job_id:
        job = db.query(Job).filter(Job.id == interview.job_id).first()
        jd_text = job.description if job else ""
    return resume_text, jd_text


def _build_qa_history(db: Session, interview_id: UUID) -> List[Dict]:
    questions = db.query(InterviewQuestion).filter(
        InterviewQuestion.interview_id == interview_id,
        InterviewQuestion.candidate_answer.isnot(None),
    ).order_by(InterviewQuestion.question_number).all()
    return [
        {
            "question": q.question_text,
            "answer": q.candidate_answer or "",
            "category": q.category,
        }
        for q in questions
    ]


def get_interview(db: Session, interview_id: UUID, user_id: UUID) -> Interview:
    return _get_interview(db, interview_id, user_id)


def get_interview_results(db: Session, interview_id: UUID, user_id: UUID) -> Dict[str, Any]:
    interview = _get_interview(db, interview_id, user_id)
    questions = db.query(InterviewQuestion).filter(
        InterviewQuestion.interview_id == interview_id
    ).order_by(InterviewQuestion.question_number).all()

    return {
        "id": interview.id,
        "status": interview.status,
        "overall_score": interview.overall_score,
        "technical_score": interview.technical_score,
        "problem_solving_score": interview.problem_solving_score,
        "communication_score": interview.communication_score,
        "completeness_score": interview.completeness_score,
        "jd_relevance_score": interview.jd_relevance_score,
        "strengths": interview.strengths,
        "weaknesses": interview.weaknesses,
        "recommendations": interview.recommendations,
        "evaluation_summary": interview.evaluation_summary,
        "question_evaluations": [
            {
                "question_id": q.id,
                "question": q.question_text,
                "candidate_answer": q.candidate_answer or "",
                "score": q.score,
                "strength": q.strength,
                "weakness": q.weakness,
                "recommendation": q.recommendation,
            }
            for q in questions
        ],
        "completed_at": interview.completed_at,
    }


def list_interviews(db: Session, user_id: UUID) -> List[Interview]:
    return (
        db.query(Interview)
        .filter(Interview.user_id == user_id)
        .order_by(Interview.created_at.desc())
        .all()
    )
