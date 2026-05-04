from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Agent Gateway"
    host: str = "127.0.0.1"
    port: int = 8000
    reload: bool = True

    max_concurrency: int = Field(default=3, ge=1)
    tool_timeout_seconds: float = Field(default=1.5, gt=0)
    overall_timeout_seconds: float = Field(default=3.0, gt=0)

    model_config = SettingsConfigDict(
        env_prefix="AGENT_GATEWAY_",
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
