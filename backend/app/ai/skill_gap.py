"""
Skill Gap Analyzer AI module.
Classifies skills from the JD into strong/partial/missing/critical based on resume evidence.
"""
import logging
from typing import Any, Dict, List

from app.ai.provider import AIProvider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a skills gap analyst.
Compare a candidate's resume skills against job requirements.
Use only evidence from the actual resume — never fabricate skill evidence."""

SKILL_GAP_PROMPT = """Perform a detailed skill gap analysis comparing the resume to the job description.

For EVERY skill mentioned in the job description, classify it and provide analysis.

Return a JSON object:
{{
  "skill_gaps": [
    {{
      "skill": "skill name",
      "status": "strong | partial | missing | critical",
      "importance": "high | medium | low",
      "reason": "why this classification was given based on resume evidence",
      "recommendation": "specific actionable recommendation to address this gap"
    }}
  ],
  "overall_gap_score": integer 0-100 (100 = no gaps, 0 = all critical gaps),
  "critical_gaps": ["list of skill names classified as critical"],
  "quick_wins": ["list of skills the candidate could demonstrate better with resume changes"]
}}

Status definitions:
- strong: Candidate has clear demonstrated experience with this skill
- partial: Candidate shows some exposure but not full proficiency
- missing: No evidence of this skill in the resume
- critical: Missing AND it is listed as required/essential in the JD

RESUME TEXT:
{resume_text}

JOB DESCRIPTION:
{jd_text}"""


class SkillGapAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def analyze(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """Classify all JD skills against resume evidence."""
        prompt = SKILL_GAP_PROMPT.format(
            resume_text=resume_text[:6000],
            jd_text=jd_text[:4000],
        )
        try:
            return self.provider.generate_structured(prompt, SYSTEM_PROMPT)
        except Exception as e:
            logger.error(f"Skill gap analysis error: {e}")
            raise
