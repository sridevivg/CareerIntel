"""
Interview Evaluator AI module.
Evaluates completed interview sessions and scores each answer.
"""
import logging
from typing import Any, Dict, List

from app.ai.provider import AIProvider
from app.utils.score_utils import clamp_score

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert interview evaluator.
Evaluate candidate answers against job requirements and expected themes.
Be honest and constructive. Scores must be integers 0–100."""

EVALUATION_PROMPT = """Evaluate this completed interview and provide comprehensive feedback.

Return a JSON object:
{{
  "overall_score": integer 0-100,
  "technical_score": integer 0-100,
  "problem_solving_score": integer 0-100,
  "communication_score": integer 0-100,
  "completeness_score": integer 0-100,
  "jd_relevance_score": integer 0-100,
  "strengths": ["list of demonstrated strengths"],
  "weaknesses": ["list of areas needing improvement"],
  "recommendations": ["list of specific preparation recommendations"],
  "evaluation_summary": "3-4 sentence overall evaluation",
  "question_evaluations": [
    {{
      "question_id": "question_id_string",
      "score": integer 0-100,
      "strength": "what the candidate did well in this answer",
      "weakness": "what was missing or could be better",
      "recommendation": "specific suggestion for improvement"
    }}
  ]
}}

Interview type: {interview_type}
Job Description: {jd_text}

Questions and Answers:
{qa_pairs}"""


class InterviewEvaluatorAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def evaluate(
        self,
        interview_type: str,
        jd_text: str,
        questions: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Evaluate all answers in a completed interview.
        Returns scores and per-question evaluations.
        """
        # Format Q&A pairs for the prompt
        qa_pairs = "\n\n".join([
            f"[Q{i+1} | ID: {q.get('id')} | {q.get('category', '')}]\n"
            f"Question: {q.get('question_text', '')}\n"
            f"Expected themes: {', '.join(q.get('expected_themes') or [])}\n"
            f"Candidate answer: {q.get('candidate_answer') or '(No answer provided)'}"
            for i, q in enumerate(questions)
        ])

        prompt = EVALUATION_PROMPT.format(
            interview_type=interview_type,
            jd_text=jd_text[:3000],
            qa_pairs=qa_pairs[:8000],
        )
        try:
            result = self.provider.generate_structured(prompt, SYSTEM_PROMPT)
            # Clamp score fields
            score_fields = [
                "overall_score", "technical_score", "problem_solving_score",
                "communication_score", "completeness_score", "jd_relevance_score",
            ]
            for field in score_fields:
                if field in result:
                    result[field] = clamp_score(result[field])
            # Clamp per-question scores
            for qe in result.get("question_evaluations", []):
                if "score" in qe:
                    qe["score"] = clamp_score(qe["score"])
            return result
        except Exception as e:
            logger.error(f"Interview evaluation error: {e}")
            raise
