import asyncio
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.engine import ExecutionEngine
from app.registry import ToolRegistry
from app.tools.base import BaseTool


class SleepTool(BaseTool):
    description = "固定延迟演示 tool"

    def __init__(self, name: str, delay_seconds: float) -> None:
        self.name = name
        self.delay_seconds = delay_seconds

    def can_handle(self, query: str) -> bool:
        return True

    async def execute(self, query: str) -> dict[str, object]:
        await asyncio.sleep(self.delay_seconds)
        return {"delay_seconds": self.delay_seconds}


async def run_serial(tools: list[SleepTool]) -> float:
    start = time.perf_counter()
    for tool in tools:
        await tool.execute("demo")
    return time.perf_counter() - start


async def run_concurrent(tools: list[SleepTool]) -> float:
    registry = ToolRegistry(tools, default_timeout=2)
    engine = ExecutionEngine(max_concurrency=3, overall_timeout_seconds=3)
    start = time.perf_counter()
    await engine.execute(tools, "demo", registry)
    return time.perf_counter() - start


async def main() -> None:
    tools = [SleepTool("tool_a", 1), SleepTool("tool_b", 1), SleepTool("tool_c", 1)]
    serial_seconds = await run_serial(tools)
    concurrent_seconds = await run_concurrent(tools)
    print(f"serial: {serial_seconds:.2f}s")
    print(f"concurrent: {concurrent_seconds:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
