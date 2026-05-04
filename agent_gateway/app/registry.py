from app.schemas import ToolInfo
from app.tools.base import BaseTool


class ToolRegistry:
    def __init__(self, tools: list[BaseTool], default_timeout: float) -> None:
        self._tools = {tool.name: tool for tool in tools}
        self._default_timeout = default_timeout

    def all(self) -> list[BaseTool]:
        return list(self._tools.values())

    def get(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def list_info(self) -> list[ToolInfo]:
        return [tool.info(self._default_timeout) for tool in self.all()]

    def timeout_for(self, tool: BaseTool) -> float:
        return tool.timeout_seconds or self._default_timeout
