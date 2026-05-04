from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().with_name(".env")


class Settings(BaseSettings):
    app_name: str = "Agent Gateway"
    host: str = "127.0.0.1"
    port: int = 8000
    reload: bool = True

    max_concurrency: int = Field(default=3, ge=1)
    tool_timeout_seconds: float = Field(default=1.5, gt=0)
    overall_timeout_seconds: float = Field(default=12.0, gt=0)

    mimo_api_key: str | None = None
    mimo_base_url: str = "https://token-plan-cn.xiaomimimo.com/v1"
    mimo_model: str = "mimo-v2.5-pro"
    mimo_timeout_seconds: float = Field(default=8.0, gt=0)
    mimo_max_tokens: int = Field(default=512, ge=1)
    mimo_temperature: float = Field(default=0.3, ge=0, le=2)

    model_config = SettingsConfigDict(
        env_prefix="AGENT_GATEWAY_",
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
