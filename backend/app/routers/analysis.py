"""Analysis router — create, run, and retrieve analysis results."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.analysis import (
    AnalysisCreateRequest,
    AnalysisResponse,
    ATSScores,
    MatchScores,
    ReadinessResponse,
    SkillGapItem,
)
from app.services import analysis_service, readiness_service

router = APIRouter(prefix="/analysis", tags=["Analysis"])


def _build_analysis_response(analysis) -> AnalysisResponse:
    """Map ORM analysis to Pydantic response schema."""
    from app.schemas.analysis import ResumeHealthScores, SkillBreakdown

    resume_health = None
    if analysis.resume_health_score is not None:
        resume_health = ResumeHealthScores(
            overall_score=analysis.resume_health_score,
            section_scores=analysis.resume_section_scores or {},
            good_sections=analysis.resume_good_sections or [],
            weak_sections=analysis.resume_weak_sections or [],
            missing_sections=analysis.resume_missing_sections or [],
            recommendations=analysis.resume_recommendations or [],
        )

    match = None
    if analysis.overall_match_score is not None:
        match = MatchScores(
            overall_score=analysis.overall_match_score,
            skill_match=analysis.skill_match_score or 0,
            experience_match=analysis.experience_match_score or 0,
            project_relevance=analysis.project_relevance_score or 0,
            education_match=analysis.education_match_score or 0,
            keyword_coverage=analysis.keyword_coverage_score or 0,
            semantic_similarity=analysis.semantic_similarity_score or 0,
            skill_breakdown=[
                SkillBreakdown(**s) for s in (analysis.match_explanations or [])
                if isinstance(s, dict)
            ],
        )

    ats = None
    if analysis.ats_overall_score is not None:
        ats = ATSScores(
            overall_score=analysis.ats_overall_score,
            keyword_optimization=analysis.ats_keyword_optimization or 0,
            structure=analysis.ats_structure_score or 0,
            formatting=analysis.ats_formatting_score or 0,
            section_completeness=analysis.ats_section_completeness or 0,
            job_relevance=analysis.ats_job_relevance or 0,
            achievement_quality=analysis.ats_achievement_quality or 0,
            working_well=analysis.ats_working_well or [],
            issues=analysis.ats_issues or [],
            recommendations=analysis.ats_recommendations or [],
        )

    skill_gaps = None
    if analysis.skill_gaps:
        skill_gaps = [SkillGapItem(**g) for g in analysis.skill_gaps if isinstance(g, dict)]

    return AnalysisResponse(
        id=analysis.id,
        user_id=analysis.user_id,
        resume_id=analysis.resume_id,
        job_id=analysis.job_id,
        status=analysis.status,
        resume_health=resume_health,
        match=match,
        ats=ats,
        skill_gaps=skill_gaps,
        created_at=analysis.created_at,
        updated_at=analysis.updated_at,
    )


@router.post("", response_model=AnalysisResponse, status_code=201,
             summary="Start a new analysis for a resume + job pair")
def create_analysis(
    data: AnalysisCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    analysis = analysis_service.create_or_get_analysis(
        db, current_user.id, data.resume_id, data.job_id
    )
    # Run the full analysis immediately
    analysis = analysis_service.run_full_analysis(db, analysis.id, current_user.id)
    return _build_analysis_response(analysis)


@router.get("", response_model=List[AnalysisResponse], summary="List all analyses")
def list_analyses(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    analyses = analysis_service.list_analyses(db, current_user.id)
    return [_build_analysis_response(a) for a in analyses]


@router.get("/{analysis_id}", response_model=AnalysisResponse, summary="Get a complete analysis")
def get_analysis(
    analysis_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    analysis = analysis_service.get_analysis(db, analysis_id, current_user.id)
    return _build_analysis_response(analysis)


@router.get("/{analysis_id}/ats", response_model=ATSScores, summary="Get ATS analysis results")
def get_ats(
    analysis_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.core.exceptions import ValidationError
    analysis = analysis_service.get_analysis(db, analysis_id, current_user.id)
    if analysis.ats_overall_score is None:
        raise ValidationError("ATS analysis has not been run yet for this analysis.")
    return ATSScores(
        overall_score=analysis.ats_overall_score,
        keyword_optimization=analysis.ats_keyword_optimization or 0,
        structure=analysis.ats_structure_score or 0,
        formatting=analysis.ats_formatting_score or 0,
        section_completeness=analysis.ats_section_completeness or 0,
        job_relevance=analysis.ats_job_relevance or 0,
        achievement_quality=analysis.ats_achievement_quality or 0,
        working_well=analysis.ats_working_well or [],
        issues=analysis.ats_issues or [],
        recommendations=analysis.ats_recommendations or [],
    )


@router.get("/{analysis_id}/skills", response_model=List[SkillGapItem], summary="Get skill gap analysis results")
def get_skills(
    analysis_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.core.exceptions import ValidationError
    analysis = analysis_service.get_analysis(db, analysis_id, current_user.id)
    if not analysis.skill_gaps:
        raise ValidationError("Skill gap analysis has not been run yet.")
    return [SkillGapItem(**g) for g in analysis.skill_gaps if isinstance(g, dict)]


@router.get("/{analysis_id}/readiness", response_model=ReadinessResponse,
            summary="Calculate career readiness score (NOT a hiring probability)")
def get_readiness(
    analysis_id: UUID,
    interview_id: Optional[UUID] = Query(None),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    readiness = readiness_service.calculate_readiness(
        db, current_user.id, analysis_id=analysis_id, interview_id=interview_id
    )
    return ReadinessResponse(
        resume_score=readiness.resume_score,
        match_score=readiness.match_score,
        skill_score=readiness.skill_score,
        interview_score=readiness.interview_score,
        overall_score=readiness.overall_score,
        label=readiness.label,
    )
