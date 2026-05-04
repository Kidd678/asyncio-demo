from typing import Any

import httpx

from app.schemas import ToolInfo
from app.tools.base import BaseTool


class LLMTool(BaseTool):
    name = "llm"
    description = "调用 LLM 兼容 OpenAI Chat Completions 的大模型接口"

    def __init__(
        self,
        api_key: str | None,
        base_url: str,
        model: str,
        timeout_seconds: float,
        max_tokens: int,
        temperature: float,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.max_tokens = max_tokens
        self.temperature = temperature

    @property
    def enabled(self) -> bool:
        return bool(self.api_key and self.model and self.base_url)

    def can_handle(self, query: str) -> bool:
        lowered = query.lower()
        keywords = (
            "llm",
            "ai",
            "解释",
            "总结",
            "生成",
            "写",
            "分析",
            "为什么",
            "怎么",
            "如何",
            "请问",
            "帮我想",
        )
        return any(keyword in lowered for keyword in keywords)

    async def execute(self, query: str) -> dict[str, Any]:
        if not self.enabled:
            raise RuntimeError("LLM 未配置，请设置 AGENT_GATEWAY_LLM_API_KEY 和 AGENT_GATEWAY_LLM_MODEL")

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "你是 Agent Gateway 中的 LLM 工具，请用简洁、准确的中文回答用户问题。",
                },
                {"role": "user", "content": query},
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.post(f"{self.base_url}/chat/completions", json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            raise RuntimeError("LLM API 调用超时") from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"LLM API 网络请求失败：{self._describe_request_error(exc)}") from exc

        if response.status_code == 401:
            raise RuntimeError("LLM API 鉴权失败，请检查 API key")
        if response.status_code == 429:
            raise RuntimeError("LLM API 请求被限流，请稍后再试")
        if response.status_code >= 400:
            raise RuntimeError(f"LLM API 调用失败：HTTP {response.status_code} {response.text[:200]}")

        data = response.json()
        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError("LLM API 未返回 choices")

        message = choices[0].get("message") or {}
        answer = message.get("content")
        if not answer:
            raise RuntimeError("LLM API 未返回文本内容")

        return {
            "answer": answer,
            "model": data.get("model", self.model),
            "usage": data.get("usage"),
            "finish_reason": choices[0].get("finish_reason"),
        }

    def _describe_request_error(self, exc: httpx.RequestError) -> str:
        message = str(exc) or repr(exc)
        if exc.__cause__:
            message = f"{message}; cause={exc.__cause__!r}"
        return message

    def info(self, default_timeout: float) -> ToolInfo:
        return ToolInfo(
            name=self.name,
            description=self.description,
            timeout_seconds=self.timeout_seconds or default_timeout,
            enabled=self.enabled,
        )
