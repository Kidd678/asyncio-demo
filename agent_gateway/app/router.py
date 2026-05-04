import time

from fastapi import APIRouter, Depends

from app.dependencies import get_engine, get_tool_registry
from app.engine import ExecutionEngine
from app.registry import ToolRegistry
from app.schemas import QueryRequest, QueryResponse, ToolInfo

api_router = APIRouter()


@api_router.post("/query", response_model=QueryResponse)
async def query(
    request: QueryRequest,
    registry: ToolRegistry = Depends(get_tool_registry),
    engine: ExecutionEngine = Depends(get_engine),
) -> QueryResponse:
    start = time.perf_counter()
    selected_tools = select_tools(request, registry)
    results = await engine.execute(selected_tools, request.query, registry) if selected_tools else []
    successes = [result for result in results if result.success]
    failures = [result for result in results if not result.success]

    return QueryResponse(
        query=request.query,
        intent=infer_intent(selected_tools),
        selected_tools=[tool.name for tool in selected_tools],
        success=bool(results) and not failures,
        partial_success=bool(successes and failures),
        latency_ms=round((time.perf_counter() - start) * 1000, 2),
        results=results,
    )


@api_router.get("/tools", response_model=list[ToolInfo])
async def tools(registry: ToolRegistry = Depends(get_tool_registry)) -> list[ToolInfo]:
    return registry.list_info()


@api_router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


def select_tools(request: QueryRequest, registry: ToolRegistry):
    preferred = [registry.get(name) for name in request.preferred_tools]
    preferred_tools = [tool for tool in preferred if tool is not None]
    if preferred_tools:
        return preferred_tools

    matched_tools = [
        tool
        for tool in registry.all()
        if tool.name != "llm" and tool.can_handle(request.query)
    ]
    if matched_tools:
        return matched_tools
    llm_tool = registry.get("llm")
    if llm_tool:
        return [llm_tool]
    search_tool = registry.get("search")
    return [search_tool] if search_tool else []


def infer_intent(selected_tools) -> str:
    names = [tool.name for tool in selected_tools]
    if not names:
        return "unknown"
    return "_".join(names)
