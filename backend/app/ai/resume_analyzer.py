"""
Resume Analyzer AI module.
Parses raw resume text into structured data and computes a health score.
Does NOT invent information — only extracts what is present in the text.
"""
import logging
from typing import Any, Dict

from app.ai.provider import AIProvider
from app.core.exceptions import AIServiceError
from app.utils.score_utils import clamp_score

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a professional resume analyzer. 
Your job is to extract ONLY information that is explicitly present in the resume text.
NEVER invent, hallucinate, or add information that is not in the resume.
If a section is missing or empty, return null or an empty list."""

PARSE_PROMPT = """Analyze the following resume text and extract structured information.

Return a JSON object with this exact structure:
{{
  "contact": {{
    "name": "string or null",
    "email": "string or null",
    "phone": "string or null",
    "location": "string or null",
    "linkedin": "string or null",
    "github": "string or null",
    "portfolio": "string or null"
  }},
  "summary": "string or null",
  "skills": ["list", "of", "skills"],
  "experience": [
    {{
      "title": "string",
      "company": "string",
      "duration": "string",
      "location": "string or null",
      "responsibilities": ["list of bullet points from resume"]
    }}
  ],
  "projects": [
    {{
      "name": "string",
      "description": "string",
      "technologies": ["list"],
      "impact": "string or null"
    }}
  ],
  "education": [
    {{
      "degree": "string",
      "institution": "string",
      "year": "string or null",
      "gpa": "string or null"
    }}
  ],
  "certifications": ["list of certification names"],
  "achievements": ["list of achievement strings"],
  "languages": ["list of languages"],
  "sections_present": ["list of section names found in the resume"]
}}

Resume text:
{resume_text}"""

HEALTH_PROMPT = """Evaluate the quality of this resume and return a health score.

Return a JSON object:
{{
  "overall_score": integer 0-100,
  "section_scores": {{
    "contact": integer 0-100,
    "summary": integer 0-100,
    "skills": integer 0-100,
    "experience": integer 0-100,
    "projects": integer 0-100,
    "education": integer 0-100,
    "certifications": integer 0-100,
    "achievements": integer 0-100
  }},
  "good_sections": ["list of section names that are strong"],
  "weak_sections": ["list of section names that need improvement"],
  "missing_sections": ["list of section names not found"],
  "recommendations": ["list of specific, actionable improvement recommendations"]
}}

Scoring criteria:
- Contact: completeness (email, phone, LinkedIn)
- Summary: clarity, specificity, length
- Skills: organization, relevance, quantity
- Experience: action verbs, quantification, relevance
- Projects: descriptions, technologies, impact
- Education: completeness
- Certifications: presence and relevance
- Achievements: quantified impact

Resume text:
{resume_text}"""


class ResumeAnalyzerAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def parse_resume(self, resume_text: str) -> Dict[str, Any]:
        """
        Extract structured data from raw resume text.
        Returns structured dict. Never adds invented information.
        """
        prompt = PARSE_PROMPT.format(resume_text=resume_text[:8000])
        try:
            result = self.provider.generate_structured(prompt, SYSTEM_PROMPT)
            return result
        except Exception as e:
            logger.error(f"Resume parse error: {e}")
            raise

    def analyze_health(self, resume_text: str) -> Dict[str, Any]:
        """
        Evaluate resume quality and produce section scores and recommendations.
        """
        prompt = HEALTH_PROMPT.format(resume_text=resume_text[:8000])
        try:
            result = self.provider.generate_structured(prompt, SYSTEM_PROMPT)
            # Ensure scores are clamped
            if "overall_score" in result:
                result["overall_score"] = clamp_score(result["overall_score"])
            if "section_scores" in result and isinstance(result["section_scores"], dict):
                result["section_scores"] = {
                    k: clamp_score(v) for k, v in result["section_scores"].items()
                }
            return result
        except Exception as e:
            logger.error(f"Resume health analysis error: {e}")
            raise
