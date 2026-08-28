"""
Resume Improver AI module.
Generates evidence-based improvement suggestions grounded in actual resume content.

CRITICAL RULE: The AI must NEVER invent experience, skills, projects, metrics,
achievements, technologies, or responsibilities not present in the resume.
Improvement = better presentation of existing content ONLY.
"""
import logging
from typing import Any, Dict, List

from app.ai.provider import AIProvider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a professional resume editor.
Your ONLY job is to improve the PRESENTATION of existing resume content.
CRITICAL SAFETY RULES:
1. NEVER add skills not mentioned in the resume
2. NEVER invent metrics, numbers, or percentages
3. NEVER add projects, roles, or companies not in the resume
4. NEVER add technologies not mentioned in the resume
5. ONLY improve phrasing, action verbs, structure, and clarity of existing content
6. If you suggest a metric, it MUST come from the resume text itself"""

IMPROVE_PROMPT = """Generate improvement suggestions for this resume based on the job description.

IMPORTANT: Only suggest improvements to content that is ALREADY in the resume.
Do not invent new experiences, skills, or achievements.

Return a JSON object:
{{
  "improvements": [
    {{
      "section": "section name (e.g. summary, experience, skills)",
      "original_text": "exact text from the resume that should be improved",
      "suggested_text": "improved version of the same content",
      "reason": "why this change improves the resume",
      "evidence": "the original resume text this is based on",
      "improvement_type": "action_verb | quantification | clarity | keywords | structure | formatting"
    }}
  ]
}}

Provide 5-10 specific, high-impact improvements.

RESUME TEXT:
{resume_text}

JOB DESCRIPTION (for context):
{jd_text}"""


class ResumeImproverAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def generate_improvements(self, resume_text: str, jd_text: str) -> List[Dict[str, Any]]:
        """
        Generate evidence-based improvement suggestions.
        Returns list of improvement dicts.
        """
        prompt = IMPROVE_PROMPT.format(
            resume_text=resume_text[:6000],
            jd_text=jd_text[:4000],
        )
        try:
            result = self.provider.generate_structured(prompt, SYSTEM_PROMPT)
            improvements = result.get("improvements", [])
            if not isinstance(improvements, list):
                logger.warning("AI returned non-list improvements")
                return []
            return improvements
        except Exception as e:
            logger.error(f"Resume improvement error: {e}")
            raise
