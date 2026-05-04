from fastapi.testclient import TestClient

from app.dependencies import get_tool_registry
from app.main import app
from app.registry import ToolRegistry
from app.tools import CalculatorTool, LLMTool, SearchTool, WeatherTool


client = TestClient(app)


def build_test_registry(llm_api_key: str | None = None) -> ToolRegistry:
    return ToolRegistry(
        tools=[
            WeatherTool(),
            SearchTool(),
            CalculatorTool(),
            LLMTool(
                api_key=llm_api_key,
                base_url="https://token-plan-cn.xiaomimimo.com/v1",
                model="mimo-chat",
                timeout_seconds=1,
                max_tokens=128,
                temperature=0.3,
            ),
        ],
        default_timeout=1,
    )


def test_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_query_returns_aggregated_result() -> None:
    response = client.post("/query", json={"query": "北京天气怎么样，帮我查一下出行建议"})

    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "北京天气怎么样，帮我查一下出行建议"
    assert "weather" in data["selected_tools"]
    assert "search" in data["selected_tools"]
    assert data["success"] is True
    assert data["partial_success"] is False
    assert len(data["results"]) >= 2


def test_tools_endpoint_lists_registry() -> None:
    app.dependency_overrides[get_tool_registry] = lambda: build_test_registry()
    response = client.get("/tools")
    app.dependency_overrides.clear()

    assert response.status_code == 200
    tools = response.json()
    names = {tool["name"] for tool in tools}
    assert {"weather", "search", "calculator", "llm"} <= names
    llm_info = next(tool for tool in tools if tool["name"] == "llm")
    assert llm_info["enabled"] is False


def test_open_ended_query_falls_back_to_llm() -> None:
    app.dependency_overrides[get_tool_registry] = lambda: build_test_registry()
    response = client.post("/query", json={"query": "请问 asyncio 适合什么场景"})
    app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["selected_tools"] == ["llm"]
    assert data["success"] is False
    assert "未配置" in data["results"][0]["error"]
