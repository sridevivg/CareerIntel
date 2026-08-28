"""
Roadmap Generator AI module.
Generates a personalized improvement roadmap based on all available analysis data.
"""
import logging
from typing import Any, Dict, List, Optional

from app.ai.provider import AIProvider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a strategic career development coach.
Generate a prioritized, actionable improvement roadmap based on candidate's skill gaps, ATS feedback, resume health, target job requirements, and optional employer feedback.
Work effectively whether or not confirmed employer feedback is provided."""

ROADMAP_PROMPT = """Generate a personalized career improvement roadmap for this candidate.

Return a JSON object:
{{
  "roadmap": [
    {{
      "title": "short action title",
      "description": "detailed description of what to do",
      "priority": "high | medium | low",
      "reason": "why this is important based on the analysis",
      "recommended_action": "specific next step to take",
      "estimated_impact": "what improvement is expected",
      "is_completed": false
    }}
  ],
  "focus_areas": ["top 3 focus areas to address first"],
  "quick_wins": ["improvements that can be made in under 1 week"],
  "long_term_goals": ["improvements that take 1-3 months"]
}}

Provide 5-8 roadmap items ordered by priority (high priority items first).

Available analysis data:
- Confirmed Employer Feedback (Optional): {confirmed_feedback}
- Resume health score: {resume_score}
- JD match score: {match_score}
- Skill score: {skill_score}
- Interview score: {interview_score}
- Critical skill gaps: {critical_gaps}
- Resume issues: {resume_issues}
- ATS issues: {ats_issues}
- Interview weaknesses: {interview_weaknesses}"""


class RoadmapGeneratorAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def generate(
        self,
        confirmed_feedback: Optional[str] = None,
        resume_score: Optional[int] = None,
        match_score: Optional[int] = None,
        skill_score: Optional[int] = None,
        interview_score: Optional[int] = None,
        critical_gaps: Optional[List[str]] = None,
        resume_issues: Optional[List[str]] = None,
        ats_issues: Optional[List[str]] = None,
        interview_weaknesses: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Generate a personalized improvement roadmap."""
        prompt = ROADMAP_PROMPT.format(
            confirmed_feedback=confirmed_feedback if confirmed_feedback and confirmed_feedback.strip() else "None provided (AI roadmap based on resume & job requirements)",
            resume_score=resume_score or "Not available",
            match_score=match_score or "Not available",
            skill_score=skill_score or "Not available",
            interview_score=interview_score or "Not available",
            critical_gaps=", ".join(critical_gaps or []) or "None identified",
            resume_issues=", ".join(resume_issues or []) or "None identified",
            ats_issues=", ".join(ats_issues or []) or "None identified",
            interview_weaknesses=", ".join(interview_weaknesses or []) or "None identified",
        )
        try:
            return self.provider.generate_structured(prompt, SYSTEM_PROMPT)
        except Exception as e:
            logger.error(f"Roadmap generation error: {e}")
            raise

