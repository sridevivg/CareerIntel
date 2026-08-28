"""
JD Analyzer AI module.
Extracts structured requirements from job description text.
"""
import logging
from typing import Any, Dict

from app.ai.provider import AIProvider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a job description analyst. 
Extract structured requirements from job descriptions.
Be precise and only include information explicitly stated in the JD."""

JD_PARSE_PROMPT = """Analyze this job description and extract structured requirements.

Return a JSON object with this exact structure:
{{
  "required_skills": ["list of must-have technical skills"],
  "preferred_skills": ["list of nice-to-have skills"],
  "technical_skills": ["list of specific technologies, tools, frameworks"],
  "soft_skills": ["list of soft skills mentioned"],
  "experience_requirements": ["list of experience level requirements as strings"],
  "education_requirements": ["list of education requirements"],
  "responsibilities": ["list of key job responsibilities"],
  "keywords": ["list of important keywords for ATS optimization"],
  "seniority_level": "entry | mid | senior | lead | manager | null",
  "domain": "primary domain/industry of the role or null"
}}

Job description:
{jd_text}"""


class JDAnalyzerAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def analyze(self, jd_text: str) -> Dict[str, Any]:
        """Extract structured requirements from a job description."""
        prompt = JD_PARSE_PROMPT.format(jd_text=jd_text[:8000])
        try:
            return self.provider.generate_structured(prompt, SYSTEM_PROMPT)
        except Exception as e:
            logger.error(f"JD analysis error: {e}")
            raise
