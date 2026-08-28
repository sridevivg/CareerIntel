"""
Abstract AI provider interface.
Concrete implementations (Gemini, OpenAI, etc.) must implement this.
Swap providers by changing which class is instantiated in get_ai_provider().
"""
import abc
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class AIProvider(abc.ABC):
    """Abstract base class for AI language model providers."""

    @abc.abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Send a prompt and return a raw text response.
        Raises AIServiceError on failure.
        """
        ...

    @abc.abstractmethod
    def generate_structured(
        self, prompt: str, system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send a prompt and return a parsed JSON dict.
        The prompt must instruct the model to return JSON.
        Raises AIServiceError on failure or invalid JSON.
        """
        ...

    @property
    @abc.abstractmethod
    def is_available(self) -> bool:
        """Return True if this provider is properly configured."""
        ...


def get_ai_provider() -> AIProvider:
    """
    Factory function — returns the configured AI provider instance or fallback chain.
    """
    from app.ai.gemini_provider import GeminiProvider
    from app.ai.openrouter_provider import OpenRouterProvider
    from app.ai.fallback_provider import FallbackAIProvider
    from app.core.config import settings

    mode = (settings.ai_provider or "auto").lower()

    openrouter = OpenRouterProvider()
    gemini = GeminiProvider()

    if mode == "openrouter":
        return openrouter
    elif mode == "gemini":
        return gemini
    elif mode == "openrouter_gemini":
        return FallbackAIProvider([openrouter, gemini])
    elif mode == "gemini_openrouter":
        return FallbackAIProvider([gemini, openrouter])
    else:  # "auto" or "fallback" (default)
        if openrouter.is_available:
            return FallbackAIProvider([openrouter, gemini])
        return FallbackAIProvider([gemini, openrouter])

