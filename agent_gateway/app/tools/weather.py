import re

import httpx

from app.tools.base import BaseTool


class WeatherTool(BaseTool):
    name = "weather"
    description = "查询天气、温度、出行建议等信息"

    def can_handle(self, query: str) -> bool:
        keywords = ("天气", "温度", "下雨", "出行", "穿衣", "weather")
        return any(keyword in query.lower() for keyword in keywords)

    def _extract_city(self, query: str) -> str:
        match = re.search(r"([一-龥]{2,6})(?:的)?天气", query)
        if match:
            return match.group(1)
        return "Shanghai"

    async def execute(self, query: str) -> dict[str, object]:
        city = self._extract_city(query)
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"https://wttr.in/{city}?format=j1")
            data = resp.json()
            current = data["current_condition"][0]
            temp_c = current["temp_C"]
            humidity = current["humidity"]
            condition = current["weatherDesc"][0]["value"]
            advice = self._build_advice(int(temp_c), condition)

        return {
            "city": city,
            "condition": condition,
            "temperature_c": int(temp_c),
            "humidity": int(humidity),
            "advice": advice,
        }

    @staticmethod
    def _build_advice(temp: int, condition: str) -> str:
        if "rain" in condition.lower():
            return "有雨，记得带伞。"
        if temp < 10:
            return "较冷，注意添衣保暖。"
        if temp > 30:
            return "较热，注意防暑防晒。"
        return "温度适宜，适合出行。"
