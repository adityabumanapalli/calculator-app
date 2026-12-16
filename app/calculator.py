"""Safe arithmetic expression evaluator.

We never use Python's built-in eval() on user input, because it can run any code.
Instead we parse the expression into a syntax tree and only allow numbers,
parentheses and the operators + - * / % ** .
"""

import ast
import math
import operator

MAX_EXPRESSION_LENGTH = 200
MAX_EXPONENT = 1000
MAX_ABS_VALUE = 1e300

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class CalculationError(ValueError):
    """Raised when an expression is invalid or cannot be calculated."""


def evaluate(expression: str) -> str:
    """Evaluate an arithmetic expression and return the result as a string."""
    expression = (expression or "").strip()
    if not expression:
        raise CalculationError("Expression is empty")
    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise CalculationError(f"Expression is too long (max {MAX_EXPRESSION_LENGTH} characters)")
    expression = expression.replace("^", "**")  # allow 2^3 as a power
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise CalculationError("Invalid expression") from exc

    try:
        value = _evaluate_node(tree.body)
    except ZeroDivisionError as exc:
        raise CalculationError("Cannot divide by zero") from exc
    except OverflowError as exc:
        raise CalculationError("Result is too large") from exc

    _check_size(value)
    return format_number(value)


def _evaluate_node(node: ast.AST) -> int | float:
    if isinstance(node, ast.Constant):
        # bool is a subclass of int, so exclude it explicitly
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise CalculationError("Only numbers are allowed")

    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        return _UNARY_OPERATORS[type(node.op)](_evaluate_node(node.operand))

    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise CalculationError(f"Exponent is too large (max {MAX_EXPONENT})")
        result = _BINARY_OPERATORS[type(node.op)](left, right)
        if isinstance(result, complex):
            raise CalculationError("Result is not a real number")
        _check_size(result)
        return result

    raise CalculationError("Unsupported expression")


def _check_size(value: int | float) -> None:
    if isinstance(value, float) and not math.isfinite(value):
        raise CalculationError("Result is too large")
    if abs(value) > MAX_ABS_VALUE:
        raise CalculationError("Result is too large")


def format_number(value: int | float) -> str:
    """Format a number for display, hiding floating-point noise like 0.30000000000000004."""
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
        value = int(value)
    if isinstance(value, int) and abs(value) < 10**15:
        return str(value)
    formatted = f"{float(value):.12g}"
    return "0" if formatted == "-0" else formatted
