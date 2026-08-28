"""
ATS Analyzer AI module.
Evaluates resume's ATS compatibility against a job description.
"""
import logging
from typing import Any, Dict

from app.ai.provider import AIProvider
from app.utils.score_utils import clamp_score

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an ATS (Applicant Tracking System) expert.
Evaluate resumes for ATS compatibility based on formatting, keywords, structure, and content quality.
All scores must be integers 0–100."""

ATS_PROMPT = """Perform an ATS compatibility analysis on this resume for the given job description.

Return a JSON object with this exact structure:
{{
  "overall_score": integer 0-100,
  "keyword_optimization": integer 0-100,
  "structure": integer 0-100,
  "formatting": integer 0-100,
  "section_completeness": integer 0-100,
  "job_relevance": integer 0-100,
  "achievement_quality": integer 0-100,
  "working_well": ["list of specific things the resume does well for ATS"],
  "issues": ["list of specific ATS problems found"],
  "recommendations": ["list of specific actionable changes to improve ATS score"]
}}

Scoring criteria:
- keyword_optimization: How well resume keywords match JD keywords
- structure: Clear sections, consistent formatting, no tables/graphics
- formatting: Plain text friendly, no headers/footers, standard fonts implied
- section_completeness: All expected sections present and complete
- job_relevance: How relevant the content is to the specific job
- achievement_quality: Quantified achievements with metrics

RESUME TEXT:
{resume_text}

JOB DESCRIPTION:
{jd_text}"""


class ATSAnalyzerAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def analyze(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """Perform ATS compatibility analysis."""
        prompt = ATS_PROMPT.format(
            resume_text=resume_text[:6000],
            jd_text=jd_text[:4000],
        )
        try:
            result = self.provider.generate_structured(prompt, SYSTEM_PROMPT)
            score_fields = [
                "overall_score", "keyword_optimization", "structure",
                "formatting", "section_completeness", "job_relevance", "achievement_quality",
            ]
            for field in score_fields:
                if field in result:
                    result[field] = clamp_score(result[field])
            return result
        except Exception as e:
            logger.error(f"ATS analysis error: {e}")
            raise
