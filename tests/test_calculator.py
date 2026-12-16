import pytest

from app.calculator import CalculationError, evaluate


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("1 + 1", "2"),
        ("10 - 4", "6"),
        ("6 * 7", "42"),
        ("10 / 4", "2.5"),
        ("9 / 3", "3"),
        ("2 + 3 * 4", "14"),
        ("(2 + 3) * 4", "20"),
        ("-5 + 2", "-3"),
        ("-(2 + 3)", "-5"),
        ("2 ** 10", "1024"),
        ("2 ^ 3", "8"),
        ("10 % 3", "1"),
        ("0.1 + 0.2", "0.3"),
        ("1 / 3", "0.333333333333"),
        ("1e20 * 10", "1e+21"),
    ],
)
def test_valid_expressions(expression, expected):
    assert evaluate(expression) == expected


@pytest.mark.parametrize(
    ("expression", "message"),
    [
        ("1 / 0", "Cannot divide by zero"),
        ("5 % 0", "Cannot divide by zero"),
        ("", "Expression is empty"),
        ("2 +", "Invalid expression"),
        ("2 ** 100000", "Exponent is too large"),
        ("10 ** 999", "Result is too large"),
        ("1e300 * 1e300", "Result is too large"),
        ("(-8) ** 0.5", "Result is not a real number"),
        ("1" * 201, "Expression is too long"),
    ],
)
def test_invalid_expressions(expression, message):
    with pytest.raises(CalculationError, match=message):
        evaluate(expression)


@pytest.mark.parametrize(
    "malicious",
    [
        "__import__('os').system('ls')",
        "open('/etc/passwd')",
        "abs(-1)",
        "'a' * 3",
        "True + 1",
        "[1, 2]",
        "x + 1",
    ],
)
def test_rejects_code_injection(malicious):
    with pytest.raises(CalculationError):
        evaluate(malicious)
