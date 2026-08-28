"""
Feedback Analyzer AI module — Rejection Intelligence.

CRITICAL RULE: Confirmed employer feedback vs AI inference MUST be clearly separated.
NEVER label AI-generated inference as confirmed employer feedback.
"""
import logging
from typing import Any, Dict, Optional

from app.ai.provider import AIProvider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a professional career analyst performing objective rejection intelligence.
You must CLEARLY SEPARATE:
1. confirmed_feedback: Exact feedback text provided by the employer (or null if none was provided).
2. ai_inferred_reasons: Potential rejection factors inferred strictly from job requirements vs candidate resume evidence.

RULES FOR REJECTION INTELLIGENCE:
- Employer feedback is OPTIONAL. If missing/null, still generate comprehensive AI-inferred rejection factors.
- Never present AI inferences as confirmed employer facts. Never say "The company rejected you because X". Instead use phrasing: "<Factor> may have contributed to the rejection because it is required in the job description but is not evidenced in the resume."
- EVERY AI-inferred reason MUST include:
  1. The factor/skill name
  2. Objective evidence from the job description vs resume
  3. A confidence level (High, Medium, or Low)
- STRICT SAFETY & COMPLIANCE RULE: NEVER infer or mention protected or sensitive characteristics (such as age, gender, race, religion, disability, appearance, personal traits, or recruiter bias). Only use objective, job-related criteria (technical skills, experience duration, education, keywords, project depth)."""

FEEDBACK_PROMPT = """Analyze this job application and generate objective rejection intelligence.

Application Status: {status}
Confirmed Employer Feedback (Optional text sent by recruiter/interviewer): {confirmed_feedback}

Return a JSON object with this exact structure:
{{
  "confirmed_feedback": "exact employer feedback text if provided, otherwise null",
  "ai_inferred_reasons": [
    "[Confidence: High] Factor: <Skill/Requirement> — <Skill/Requirement> may have contributed because <evidence from JD vs Resume>"
  ],
  "skill_gaps": [
    "<Missing or partial skill name>: <Evidence from JD vs Resume>"
  ],
  "resume_issues": [
    "<Resume content or formatting issue with evidence>"
  ],
  "interview_issues": [
    "<Interview performance issue if applicable, otherwise omit or null>"
  ],
  "inference_disclaimer": "Potential rejection factors below are AI-inferred from the candidate's resume and job requirements. They are not confirmed reasons from the employer."
}}

Provide 3-6 objective, evidence-backed AI-inferred rejection reasons.

RESUME TEXT:
{resume_text}

JOB DESCRIPTION:
{jd_text}

MATCH SCORE: {match_score}
INTERVIEW SCORE: {interview_score}"""


class FeedbackAnalyzerAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def analyze(
        self,
        resume_text: str,
        jd_text: str,
        status: str,
        confirmed_feedback: Optional[str] = None,
        match_score: Optional[int] = None,
        interview_score: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Generate rejection intelligence.
        Strictly separates confirmed feedback from AI inference.
        """
        prompt = FEEDBACK_PROMPT.format(
            status=status,
            confirmed_feedback=confirmed_feedback if confirmed_feedback and confirmed_feedback.strip() else "No specific employer feedback was provided.",
            resume_text=resume_text[:4000],
            jd_text=jd_text[:3000],
            match_score=match_score or "Unknown",
            interview_score=interview_score or "Unknown",
        )
        try:
            result = self.provider.generate_structured(prompt, SYSTEM_PROMPT)
            # Normalize ai_inferred_reasons if needed
            raw_reasons = result.get("ai_inferred_reasons", [])
            normalized_reasons = []
            for r in raw_reasons:
                if isinstance(r, dict):
                    factor = r.get("factor", "Requirement Gap")
                    evidence = r.get("evidence", "")
                    confidence = r.get("confidence", "High")
                    normalized_reasons.append(f"[Confidence: {confidence}] Factor: {factor} — {evidence}")
                elif isinstance(r, str):
                    normalized_reasons.append(r)
            result["ai_inferred_reasons"] = normalized_reasons
            return result
        except Exception as e:
            logger.error(f"Feedback analysis error: {e}")
            raise
