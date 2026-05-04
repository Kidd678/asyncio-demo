import pytest

from app.tools.calculator import CalculatorTool


@pytest.mark.asyncio
async def test_calculator_evaluates_safe_expression() -> None:
    tool = CalculatorTool()

    result = await tool.execute("帮我计算 (1 + 2) * 3")

    assert result["expression"] == "(1 + 2) * 3"
    assert result["result"] == 9


@pytest.mark.asyncio
async def test_calculator_rejects_unsafe_expression() -> None:
    tool = CalculatorTool()

    with pytest.raises(ValueError):
        await tool.execute("__import__('os').system('echo bad')")
