import asyncio
import random

from app.tools.base import BaseTool


class WeatherTool(BaseTool):
    name = "weather"
    description = "查询天气、温度、出行建议等信息"

    def can_handle(self, query: str) -> bool:
        keywords = ("天气", "温度", "下雨", "出行", "穿衣", "weather")
        return any(keyword in query.lower() for keyword in keywords)

    async def execute(self, query: str) -> dict[str, object]:
        await asyncio.sleep(random.uniform(0.2, 0.8))
        city = "北京" if "北京" in query else "当前城市"
        return {
            "city": city,
            "condition": "多云",
            "temperature_c": 23,
            "advice": "适合通勤，晚间可能转凉。",
        }
