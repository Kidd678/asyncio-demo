import asyncio
import time

from app.registry import ToolRegistry
from app.schemas import ToolResult
from app.tools.base import BaseTool


class ExecutionEngine:
    def __init__(self, max_concurrency: int, overall_timeout_seconds: float) -> None:
        self._semaphore = asyncio.Semaphore(max_concurrency)
        self._overall_timeout_seconds = overall_timeout_seconds

    async def execute(self, tools: list[BaseTool], query: str, registry: ToolRegistry) -> list[ToolResult]:
        try:
            return await asyncio.wait_for(
                self._execute_tools(tools, query, registry),
                timeout=self._overall_timeout_seconds,
            )
        except asyncio.TimeoutError:
            return [
                ToolResult(
                    tool_name=tool.name,
                    success=False,
                    latency_ms=0,
                    error="整体执行超时，任务已取消",
                )
                for tool in tools
            ]

    async def _execute_tools(
        self,
        tools: list[BaseTool],
        query: str,
        registry: ToolRegistry,
    ) -> list[ToolResult]:
        tasks: dict[str, asyncio.Task[ToolResult]] = {}
        async with asyncio.TaskGroup() as task_group:
            for tool in tools:
                tasks[tool.name] = task_group.create_task(
                    self._execute_one(tool, query, registry.timeout_for(tool))
                )
        return [tasks[tool.name].result() for tool in tools]

    async def _execute_one(self, tool: BaseTool, query: str, timeout_seconds: float) -> ToolResult:
        start = time.perf_counter()
        async with self._semaphore:
            try:
                data = await asyncio.wait_for(tool.execute(query), timeout=timeout_seconds)
                return ToolResult(
                    tool_name=tool.name,
                    success=True,
                    latency_ms=self._elapsed_ms(start),
                    data=data,
                )
            except asyncio.TimeoutError:
                return ToolResult(
                    tool_name=tool.name,
                    success=False,
                    latency_ms=self._elapsed_ms(start),
                    error=f"tool 超时，限制为 {timeout_seconds:.2f}s",
                )
            except Exception as exc:
                return ToolResult(
                    tool_name=tool.name,
                    success=False,
                    latency_ms=self._elapsed_ms(start),
                    error=str(exc),
                )

    def _elapsed_ms(self, start: float) -> float:
        return round((time.perf_counter() - start) * 1000, 2)
