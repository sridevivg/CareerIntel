"""
Google Gemini AI provider implementation.
Uses google-generativeai SDK.
"""
import json
import logging
import re
from typing import Any, Dict, Optional

from app.ai.provider import AIProvider
from app.core.config import settings
from app.core.exceptions import AINotConfiguredError, AIServiceError

logger = logging.getLogger(__name__)


class GeminiProvider(AIProvider):
    """Concrete implementation of AIProvider using Google Gemini."""

    def __init__(self):
        self._model = None
        self._configured = False
        if settings.ai_enabled:
            self._setup()

    def _setup(self):
        try:
            import os
            import google.generativeai as genai

            api_key = (settings.gemini_api_key or "").strip("'\" \t\r\n")
            if not api_key:
                logger.warning("Gemini API key is empty or not configured.")
                self._configured = False
                return

            # Ensure both GOOGLE_API_KEY and GEMINI_API_KEY in os.environ match configured key
            os.environ["GOOGLE_API_KEY"] = api_key
            os.environ["GEMINI_API_KEY"] = api_key

            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(
                model_name=settings.gemini_model,
                generation_config={
                    "temperature": 0.2,       # Low temp for structured, factual output
                    "top_p": 0.8,
                    "max_output_tokens": 8192,
                },
            )
            self._configured = True
            logger.info(f"Gemini provider configured with model: {settings.gemini_model}")
        except Exception as e:
            logger.error(f"Failed to configure Gemini provider: {e}")
            self._configured = False

    @property
    def is_available(self) -> bool:
        return self._configured and self._model is not None

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        if not self.is_available:
            raise AINotConfiguredError()

        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt

        try:
            response = self._model.generate_content(full_prompt)
            if response.text:
                return response.text.strip()
            raise AIServiceError("Gemini returned an empty response.")
        except AINotConfiguredError:
            raise
        except Exception as e:
            logger.error(f"Gemini generate error: {e}")
            err_str = str(e)
            err_code = getattr(e, "code", None)

            from google.api_core import exceptions as g_exceptions
            if isinstance(e, g_exceptions.Unauthenticated) or "401" in err_str or "UNAUTHENTICATED" in err_str:
                raise AIServiceError("AI service authentication is not configured correctly.")
            elif isinstance(e, g_exceptions.ResourceExhausted) or "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                raise AIServiceError("AI service usage limit reached. Please try again later.")
            elif isinstance(e, g_exceptions.PermissionDenied) or "403" in err_str or "PERMISSION_DENIED" in err_str:
                raise AIServiceError("AI service access is not permitted.")
            elif isinstance(e, (g_exceptions.ServiceUnavailable, g_exceptions.InternalServerError)) or "500" in err_str or "503" in err_str:
                raise AIServiceError("AI service is temporarily unavailable.")

            raise AIServiceError("AI service generation failed. Please try again later.")

    def generate_structured(
        self, prompt: str, system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate and parse a JSON response.
        Extracts JSON from code blocks if the model wraps it.
        """
        json_instruction = (
            "\n\nCRITICAL: Your response must be ONLY valid JSON. "
            "Do not include any explanation, markdown, or code fences. "
            "Return raw JSON only."
        )

        raw_text = self.generate(prompt + json_instruction, system_prompt)

        # Strip markdown code fences if present
        raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text, flags=re.MULTILINE)
        raw_text = re.sub(r"\s*```$", "", raw_text, flags=re.MULTILINE)
        raw_text = raw_text.strip()

        try:
            return json.loads(raw_text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini JSON response: {e}\nRaw: {raw_text[:500]}")
            raise AIServiceError(
                "AI returned invalid structured data. Please try again.",
                detail=f"JSON parse error: {str(e)}",
            )
