"""
OpenRouter AI provider implementation.
Uses OpenRouter API (OpenAI-compatible REST interface) via httpx.
"""
import json
import logging
import re
from typing import Any, Dict, Optional
import httpx

from app.ai.provider import AIProvider
from app.core.config import settings
from app.core.exceptions import AINotConfiguredError, AIServiceError

logger = logging.getLogger(__name__)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterProvider(AIProvider):
    """Concrete implementation of AIProvider using OpenRouter."""

    def __init__(self):
        self._api_key = (settings.openrouter_api_key or "").strip("'\" \t\r\n")
        self._model = (settings.openrouter_model or "google/gemma-4-31b-it:free").strip()

    @property
    def is_available(self) -> bool:
        return bool(self._api_key and self._api_key != "your_openrouter_api_key_here")

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        if not self.is_available:
            raise AINotConfiguredError("OpenRouter API key is not configured.")

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "HTTP-Referer": "https://careerintel.ai",
            "X-Title": "CareerIntel AI",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self._model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 4096,
        }

        try:
            with httpx.Client(timeout=120.0) as client:
                res = client.post(OPENROUTER_URL, headers=headers, json=payload)

            if res.status_code == 200:
                data = res.json()
                choices = data.get("choices", [])
                if choices and "message" in choices[0]:
                    content = choices[0]["message"].get("content", "").strip()
                    if content:
                        return content
                raise AIServiceError("OpenRouter returned an empty response.")

            err_msg = res.text[:300]
            logger.error(f"OpenRouter HTTP {res.status_code}: {err_msg}")

            if res.status_code == 401:
                raise AIServiceError("OpenRouter API key authentication failed.")
            elif res.status_code == 429:
                raise AIServiceError("OpenRouter API usage limit reached. Please try again later.")
            elif res.status_code in (500, 502, 503, 504):
                raise AIServiceError("OpenRouter AI service is temporarily unavailable.")
            else:
                raise AIServiceError(f"OpenRouter AI generation failed (HTTP {res.status_code}).")

        except AINotConfiguredError:
            raise
        except AIServiceError:
            raise
        except httpx.TimeoutException:
            logger.error("OpenRouter request timed out.")
            raise AIServiceError("OpenRouter API request timed out.")
        except Exception as e:
            logger.error(f"OpenRouter provider error: {e}")
            raise AIServiceError("OpenRouter AI generation failed.")

    def generate_structured(
        self, prompt: str, system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate and parse a JSON response from OpenRouter.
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
            logger.error(f"Failed to parse OpenRouter JSON response: {e}\nRaw: {raw_text[:500]}")
            raise AIServiceError(
                "AI returned invalid structured data. Please try again.",
                detail=f"JSON parse error: {str(e)}",
            )
