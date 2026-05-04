from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class QueryPriority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, examples=["北京天气怎么样，顺便帮我查一下出行建议"])
    preferred_tools: list[str] = Field(default_factory=list)
    priority: QueryPriority = QueryPriority.normal


class ToolInfo(BaseModel):
    name: str
    description: str
    timeout_seconds: float
    enabled: bool = True


class ToolResult(BaseModel):
    tool_name: str
    success: bool
    latency_ms: float
    data: dict[str, Any] | None = None
    error: str | None = None


class QueryResponse(BaseModel):
    query: str
    intent: str
    selected_tools: list[str]
    success: bool
    partial_success: bool
    latency_ms: float
    results: list[ToolResult]
