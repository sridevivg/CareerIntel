"""
Interviewer AI module.
Generates adaptive interview questions based on the candidate profile, job, and previous answers.
The BACKEND controls question sequencing — not the frontend.
"""
import logging
from typing import Any, Dict, List, Optional

from app.ai.provider import AIProvider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert technical interviewer.
Generate interview questions that are relevant to the candidate's background and the job requirements.
Adapt questions based on previous answers — probe weaknesses, build on strengths."""

FIRST_QUESTION_PROMPT = """Generate the first interview question for this candidate.

Interview type: {interview_type}
Total questions planned: {total_questions}

Return a JSON object:
{{
  "question_text": "the interview question",
  "category": "technical | behavioral | situational",
  "difficulty": "easy | medium | hard",
  "expected_themes": ["list of themes or concepts a strong answer should cover"]
}}

RESUME (candidate background):
{resume_text}

JOB DESCRIPTION (target role):
{jd_text}"""

NEXT_QUESTION_PROMPT = """Generate the next adaptive interview question.

Interview type: {interview_type}
Question number: {question_number} of {total_questions}
Previous category: {prev_category}

Previous questions and answers so far:
{qa_history}

Based on the candidate's previous answers, generate a question that:
1. If previous answer was weak: probes or clarifies that area
2. If previous answer was strong: moves to a new required area
3. Covers areas not yet explored relevant to the job

Return a JSON object:
{{
  "question_text": "the interview question",
  "category": "technical | behavioral | situational",
  "difficulty": "easy | medium | hard",
  "expected_themes": ["list of themes a strong answer should cover"]
}}

JOB DESCRIPTION:
{jd_text}"""


class InterviewerAI:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    def generate_first_question(
        self,
        interview_type: str,
        total_questions: int,
        resume_text: str,
        jd_text: str,
    ) -> Dict[str, Any]:
        """Generate the opening question for a new interview session."""
        prompt = FIRST_QUESTION_PROMPT.format(
            interview_type=interview_type,
            total_questions=total_questions,
            resume_text=resume_text[:4000],
            jd_text=jd_text[:3000],
        )
        try:
            return self.provider.generate_structured(prompt, SYSTEM_PROMPT)
        except Exception as e:
            logger.error(f"First question generation error: {e}")
            raise

    def generate_next_question(
        self,
        interview_type: str,
        question_number: int,
        total_questions: int,
        prev_category: Optional[str],
        qa_history: List[Dict[str, str]],
        jd_text: str,
    ) -> Dict[str, Any]:
        """Generate the next adaptive question based on conversation context."""
        # Format Q&A history for the prompt
        history_str = "\n".join([
            f"Q{i+1} [{qa.get('category', '')}]: {qa.get('question', '')}\n"
            f"A{i+1}: {qa.get('answer', '')[:500]}"
            for i, qa in enumerate(qa_history[-5:])  # Last 5 only to stay within context
        ])

        prompt = NEXT_QUESTION_PROMPT.format(
            interview_type=interview_type,
            question_number=question_number,
            total_questions=total_questions,
            prev_category=prev_category or "none",
            qa_history=history_str,
            jd_text=jd_text[:3000],
        )
        try:
            return self.provider.generate_structured(prompt, SYSTEM_PROMPT)
        except Exception as e:
            logger.error(f"Next question generation error: {e}")
            raise
