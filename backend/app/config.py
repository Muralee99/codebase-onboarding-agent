"""Environment-driven application settings."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # MongoDB
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "onboarding_agent"

    # GitLab Orbit REST API. Blank ORBIT_API_URL => mock mode.
    orbit_api_url: str = ""
    gitlab_token: str = ""

    # LLM
    anthropic_api_key: str = ""
    llm_model: str = "claude-opus-4-8"

    # App behaviour
    cache_ttl_seconds: int = 900
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def orbit_mock_mode(self) -> bool:
        """True when no real Orbit endpoint is configured."""
        return not (self.orbit_api_url and self.gitlab_token)


@lru_cache
def get_settings() -> Settings:
    return Settings()
