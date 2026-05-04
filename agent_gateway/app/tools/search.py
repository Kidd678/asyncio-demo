import asyncio
import random

from app.tools.base import BaseTool


class SearchTool(BaseTool):
    name = "search"
    description = "模拟搜索召回，返回与 query 相关的摘要信息"

    def can_handle(self, query: str) -> bool:
        keywords = ("查", "搜索", "新闻", "资料", "建议", "search", "什么是")
        return any(keyword in query.lower() for keyword in keywords)

    async def execute(self, query: str) -> dict[str, object]:
        await asyncio.sleep(random.uniform(0.3, 0.9))
        return {
            "summary": f"已为 query 召回 3 条相关信息：{query}",
            "documents": [
                {"title": "相关结果 1", "score": 0.92},
                {"title": "相关结果 2", "score": 0.87},
                {"title": "相关结果 3", "score": 0.81},
            ],
        }
