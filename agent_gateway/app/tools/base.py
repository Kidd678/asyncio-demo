from abc import ABC, abstractmethod
from typing import Any

from app.schemas import ToolInfo


class BaseTool(ABC):
    name: str
    description: str
    timeout_seconds: float | None = None

    @abstractmethod
    def can_handle(self, query: str) -> bool:
        """Return whether this tool is a good fit for the query."""

    @abstractmethod
    async def execute(self, query: str) -> dict[str, Any]:
        """Execute tool logic and return JSON-serializable data."""

    def info(self, default_timeout: float) -> ToolInfo:
        return ToolInfo(
            name=self.name,
            description=self.description,
            timeout_seconds=self.timeout_seconds or default_timeout,
        )
