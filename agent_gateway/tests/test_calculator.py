import pytest

from app.tools.calculator import CalculatorTool


@pytest.mark.asyncio
async def test_calculator_evaluates_safe_expression() -> None:
    tool = CalculatorTool()

    result = await tool.execute("帮我计算 (1 + 2) * 3")

    assert result["expression"] == "(1 + 2) * 3"
    assert result["result"] == 9


@pytest.mark.asyncio
async def test_calculator_evaluates_chinese_expression() -> None:
    tool = CalculatorTool()

    result = await tool.execute("帮我计算一下3乘3加5等于多少")

    assert result["expression"] == "3*3+5"
    assert result["result"] == 14


@pytest.mark.asyncio
async def test_calculator_rejects_unsafe_expression() -> None:
    tool = CalculatorTool()

    with pytest.raises(ValueError):
        await tool.execute("__import__('os').system('echo bad')")
