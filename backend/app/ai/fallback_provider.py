"""
Fallback AI provider chain implementation.
Tries primary provider first, falling back to secondary providers if configured/available.
"""
import logging
from typing import Any, Dict, List, Optional
from app.ai.provider import AIProvider
from app.core.config import settings
from app.core.exceptions import AINotConfiguredError, AIServiceError

logger = logging.getLogger(__name__)


class FallbackAIProvider(AIProvider):
    """Provider chain that attempts multiple AI Providers in order until one succeeds."""

    def __init__(self, providers: List[AIProvider]):
        self.providers = [p for p in providers if p is not None]

    @property
    def is_available(self) -> bool:
        return any(p.is_available for p in self.providers)

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        if not self.providers:
            raise AINotConfiguredError("No AI providers are configured.")

        attempts_errors = []

        for idx, provider in enumerate(self.providers):
            provider_name = provider.__class__.__name__
            key_status = "Configured" if provider.is_available else "Not Configured"
            logger.info(
                f"[AI Chain] Attempt #{idx+1}/{len(self.providers)}: {provider_name} "
                f"({key_status}) | Mode: {settings.ai_provider}"
            )

            if not provider.is_available:
                logger.info(f"[AI Chain] {provider_name} is unconfigured. Proceeding to next provider...")
                attempts_errors.append((provider_name, "Provider unconfigured / key missing"))
                continue

            try:
                result = provider.generate(prompt, system_prompt)
                logger.info(f"[AI Chain] {provider_name} successfully generated response.")
                return result
            except Exception as e:
                logger.warning(f"[AI Chain] {provider_name} failed: {e}. Attempting fallback...")
                attempts_errors.append((provider_name, str(e)))

        # All providers failed or were unconfigured
        logger.error(f"[AI Chain] All AI providers failed. Attempts summary: {attempts_errors}")
        raise AIServiceError("All configured AI providers are currently unavailable. Please try again later.")

    def generate_structured(
        self, prompt: str, system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        if not self.providers:
            raise AINotConfiguredError("No AI providers are configured.")

        attempts_errors = []

        for idx, provider in enumerate(self.providers):
            provider_name = provider.__class__.__name__
            key_status = "Configured" if provider.is_available else "Not Configured"
            logger.info(
                f"[AI Chain] Structured Attempt #{idx+1}/{len(self.providers)}: {provider_name} "
                f"({key_status}) | Mode: {settings.ai_provider}"
            )

            if not provider.is_available:
                logger.info(f"[AI Chain] {provider_name} is unconfigured. Proceeding to next provider...")
                attempts_errors.append((provider_name, "Provider unconfigured / key missing"))
                continue

            try:
                result = provider.generate_structured(prompt, system_prompt)
                logger.info(f"[AI Chain] {provider_name} successfully generated structured response.")
                return result
            except Exception as e:
                logger.warning(f"[AI Chain] {provider_name} structured generation failed: {e}. Attempting fallback...")
                attempts_errors.append((provider_name, str(e)))

        # All providers failed or were unconfigured
        logger.error(f"[AI Chain] All AI providers failed structured generation. Attempts summary: {attempts_errors}")
        raise AIServiceError("All configured AI providers are currently unavailable. Please try again later.")
