import ast
import operator
import re
from typing import Callable

from app.tools.base import BaseTool


class CalculatorTool(BaseTool):
    name = "calculator"
    description = "执行安全的四则运算"

    _operators: dict[type[ast.operator], Callable[[float, float], float]] = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    def can_handle(self, query: str) -> bool:
        keywords = ("计算", "算一下", "加", "减", "乘", "除", "calculator")
        normalized_query = self._normalize_chinese_expression(query)
        has_expression = bool(re.search(r"\d+\s*[-+*/%]\s*\d+", normalized_query))
        return has_expression or any(keyword in query.lower() for keyword in keywords)

    async def execute(self, query: str) -> dict[str, object]:
        expression = self._extract_expression(query)
        result = self._safe_eval(expression)
        return {"expression": expression, "result": result}

    def _extract_expression(self, query: str) -> str:
        normalized_query = self._normalize_chinese_expression(query)
        match = re.search(r"[\d\s+\-*/%().]+", normalized_query)
        if not match:
            raise ValueError("没有找到可计算的表达式")
        expression = match.group(0).strip()
        if not expression:
            raise ValueError("表达式为空")
        return expression

    def _normalize_chinese_expression(self, query: str) -> str:
        replacements = {
            "加上": "+",
            "加": "+",
            "减去": "-",
            "减": "-",
            "乘以": "*",
            "乘": "*",
            "除以": "/",
            "除": "/",
            "等于": "",
            "是多少": "",
            "多少": "",
            "？": "",
            "?": "",
        }
        normalized = query
        for word, symbol in replacements.items():
            normalized = normalized.replace(word, symbol)
        return normalized

    def _safe_eval(self, expression: str) -> float:
        try:
            node = ast.parse(expression, mode="eval")
        except SyntaxError as exc:
            raise ValueError("表达式语法错误") from exc
        return self._eval_node(node.body)

    def _eval_node(self, node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in self._operators:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return self._operators[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -self._eval_node(node.operand)
        raise ValueError("仅支持数字和四则运算表达式")
