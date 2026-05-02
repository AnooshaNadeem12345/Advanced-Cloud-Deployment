"""
Application configuration using pydantic-settings.

Loads environment variables and validates them at startup.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    All settings are validated at application startup to fail fast
    on misconfiguration.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database Configuration
    database_url: str

    # Better Auth Configuration
    better_auth_secret: str
    better_auth_url: str

    # Environment
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False

    # JWT Configuration
    jwt_algorithm: str = "HS256"
    jwt_max_expiration_days: int = 7

    # OpenRouter / AI Agent Configuration
    openrouter_api_key: str = ""
    openrouter_model: str = "anthropic/claude-3.5-sonnet"
    mcp_server_url: str = "http://localhost:8000"

    # Frontend URL (for CORS)
    frontend_url: str = ""

    # Advanced Features (Spec 005)
    # Redis Configuration
    redis_url: str = "redis://localhost:6379/0"

    # Email Notifications (SendGrid)
    sendgrid_api_key: str = ""
    sendgrid_from_email: str = "noreply@taskmanager.com"

    # Push Notifications (Firebase Cloud Messaging)
    fcm_server_key: str = ""

    # Feature Flags
    enable_background_jobs: bool = True
    enable_realtime_events: bool = True

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment == "development"


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Uses LRU cache to avoid reloading settings on every access.
    Call this function to get the application settings.

    Returns:
        Settings: Validated application settings instance.
    """
    return Settings()


# Global settings instance
settings = get_settings()
