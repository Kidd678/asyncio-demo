import asyncio

import pytest

from app.engine import ExecutionEngine
from app.registry import ToolRegistry
from app.tools.base import BaseTool


class DemoTool(BaseTool):
    description = "测试 tool"

    def __init__(self, name: str, delay: float = 0, should_fail: bool = False) -> None:
        self.name = name
        self.delay = delay
        self.should_fail = should_fail

    def can_handle(self, query: str) -> bool:
        return True

    async def execute(self, query: str) -> dict[str, object]:
        await asyncio.sleep(self.delay)
        if self.should_fail:
            raise RuntimeError("boom")
        return {"query": query, "tool": self.name}


@pytest.mark.asyncio
async def test_engine_keeps_successful_tools_when_one_fails() -> None:
    tools = [DemoTool("ok"), DemoTool("bad", should_fail=True)]
    registry = ToolRegistry(tools, default_timeout=1)
    engine = ExecutionEngine(max_concurrency=2, overall_timeout_seconds=2)

    results = await engine.execute(tools, "hello", registry)

    assert [result.success for result in results] == [True, False]
    assert results[1].error == "boom"


@pytest.mark.asyncio
async def test_engine_marks_tool_timeout() -> None:
    tools = [DemoTool("slow", delay=0.05)]
    registry = ToolRegistry(tools, default_timeout=0.01)
    engine = ExecutionEngine(max_concurrency=1, overall_timeout_seconds=1)

    results = await engine.execute(tools, "hello", registry)

    assert results[0].success is False
    assert "超时" in results[0].error
