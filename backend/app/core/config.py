"""
Core configuration — loads all settings from environment variables via .env.
Uses pydantic-settings for type-safe configuration.
"""
from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────────
    app_name: str = "Resume Analyzer API"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True

    # ── Database ─────────────────────────────────────────────────────────────
    database_url: str

    # ── JWT ──────────────────────────────────────────────────────────────────
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080  # 7 days

    # ── AI Provider ───────────────────────────────────────────────────────────
    ai_provider: str = "auto"
    openrouter_api_key: str = ""
    openrouter_model: str = "minimax/minimax-m3:free"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.6-flash"

    # ── File Storage ──────────────────────────────────────────────────────────
    upload_dir: str = "uploads"
    max_upload_size_mb: int = 10

    # ── CORS ──────────────────────────────────────────────────────────────────
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ]

    # ── Logging ───────────────────────────────────────────────────────────────
    log_level: str = "INFO"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except Exception:
                return [origin.strip() for origin in v.split(",")]
        return v

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    @property
    def ai_enabled(self) -> bool:
        has_gemini = bool(self.gemini_api_key and self.gemini_api_key != "your_gemini_api_key_here")
        has_openrouter = bool(self.openrouter_api_key and self.openrouter_api_key != "your_openrouter_api_key_here")
        return has_gemini or has_openrouter


# Singleton settings instance
settings = Settings()
