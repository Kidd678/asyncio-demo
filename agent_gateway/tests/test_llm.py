import pytest
from httpx import AsyncClient, MockTransport, Request, Response

from app.tools.llm import LLMTool


@pytest.mark.asyncio
async def test_llm_tool_parses_openai_compatible_response(monkeypatch) -> None:
    def handler(request: Request) -> Response:
        assert request.url.path == "/v1/chat/completions"
        assert request.headers["Authorization"] == "Bearer test-key"
        return Response(
            200,
            json={
                "model": "mimo-chat",
                "choices": [
                    {
                        "message": {"role": "assistant", "content": "你好，我是 Mimo。"},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 10, "completion_tokens": 6, "total_tokens": 16},
            },
        )

    transport = MockTransport(handler)

    def client_factory(*args, **kwargs):
        kwargs["transport"] = transport
        return AsyncClient(*args, **kwargs)

    monkeypatch.setattr("app.tools.llm.httpx.AsyncClient", client_factory)
    tool = LLMTool(
        api_key="test-key",
        base_url="https://token-plan-cn.xiaomimimo.com/v1",
        model="mimo-chat",
        timeout_seconds=8,
        max_tokens=128,
        temperature=0.3,
    )

    result = await tool.execute("介绍一下 asyncio")

    assert result["answer"] == "你好，我是 Mimo。"
    assert result["model"] == "mimo-chat"
    assert result["usage"]["total_tokens"] == 16


@pytest.mark.asyncio
async def test_llm_tool_requires_configuration() -> None:
    tool = LLMTool(
        api_key=None,
        base_url="https://token-plan-cn.xiaomimimo.com/v1",
        model="mimo-chat",
        timeout_seconds=8,
        max_tokens=128,
        temperature=0.3,
    )

    with pytest.raises(RuntimeError, match="未配置"):
        await tool.execute("介绍一下 asyncio")
