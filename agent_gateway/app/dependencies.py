from functools import lru_cache

from config import Settings, get_settings
from app.engine import ExecutionEngine
from app.registry import ToolRegistry
from app.tools import CalculatorTool, SearchTool, WeatherTool


@lru_cache
def get_tool_registry() -> ToolRegistry:
    settings = get_settings()
    return ToolRegistry(
        tools=[WeatherTool(), SearchTool(), CalculatorTool()],
        default_timeout=settings.tool_timeout_seconds,
    )


@lru_cache
def get_engine() -> ExecutionEngine:
    settings = get_settings()
    return ExecutionEngine(
        max_concurrency=settings.max_concurrency,
        overall_timeout_seconds=settings.overall_timeout_seconds,
    )


def get_config() -> Settings:
    return get_settings()
