"""
Resume ↔ JD Matcher AI module.
Compares a resume against a job description and returns match scores with explanations.
Evidence must come from the actual resume text.
"""
import logging
from typing import Any, Dict

from app.ai.provider import AIProvider
from app.utils.score_utils import clamp_score

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a professional resume-to-job-description matcher.
Compare resumes against job descriptions honestly and accurately.
All evidence cited must come from the actual resume text — never invent evidence.
Scores must be integers 0–100."""

MATCH_PROMPT = """Compare this resume against the job description and return a detailed match analysis.

Return a JSON object with this exact structure:
{{
  "overall_score": integer 0-100,
  "skill_match": integer 0-100,
  "experience_match": integer 0-100,
  "project_relevance": integer 0-100,
  "education_match": integer 0-100,
  "keyword_coverage": integer 0-100,
  "semantic_similarity": integer 0-100,
  "skill_breakdown": [
    {{
      "skill": "skill name",
      "status": "strong | partial | missing",
      "importance": "high | medium | low",
      "evidence": "direct quote or reference from the resume, or null if missing",
      "recommendation": "specific actionable suggestion"
    }}
  ],
  "match_summary": "2-3 sentence overall match summary"
}}

Include ALL skills from the job description in skill_breakdown.

RESUME TEXT:
{resume_text}

JOB DESCRIPTION:
{jd_text}"""


class ResumeJDMatcherAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def match(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """
        Compute match scores between a resume and job description.
        Returns structured match analysis with per-skill evidence.
        """
        prompt = MATCH_PROMPT.format(
            resume_text=resume_text[:6000],
            jd_text=jd_text[:4000],
        )
        try:
            result = self.provider.generate_structured(prompt, SYSTEM_PROMPT)
            # Clamp all score fields
            for field in [
                "overall_score", "skill_match", "experience_match",
                "project_relevance", "education_match", "keyword_coverage", "semantic_similarity",
            ]:
                if field in result:
                    result[field] = clamp_score(result[field])
            return result
        except Exception as e:
            logger.error(f"Resume-JD match error: {e}")
            raise
