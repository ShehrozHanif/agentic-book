"""
Configuration management for AI Textbook Tutor Backend.

Uses pydantic-settings for environment variable loading and validation.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_env: Literal["development", "staging", "production"] = "development"
    app_debug: bool = True
    app_port: int = 8000

    # Authentication
    auth_secret_key: str = "development-secret-key-change-in-production"
    auth_algorithm: str = "HS256"
    auth_access_token_expire_minutes: int = 60

    # AI/LLM Configuration
    openai_api_key: str = ""
    gemini_api_key: str = ""
    router_model: str = "gemini-1.5-flash"
    router_confidence_threshold: float = 0.7
    tutor_model: str = "gpt-4-turbo-preview"

    # Book Content
    book_content_path: str = "./data/book"
    book_id: str = "fundamentals-of-ml"
    book_title: str = "Fundamentals of Machine Learning"
    book_edition: str = "3rd Edition"

    # Frontend
    frontend_url: str = "http://localhost:3000"

    # Logging
    log_level: str = "INFO"
    log_format: str = "json"

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Convenience export
settings = get_settings()
