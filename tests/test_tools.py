from app.agent.tools.calculator import calculator


def test_calculator_basic():
    assert calculator.invoke({"expression": "(2 + 3) * 4"}) == "20"


def test_calculator_rejects_code():
    result = calculator.invoke({"expression": "__import__('os').system('ls')"})
    assert result.startswith("Could not calculate")
