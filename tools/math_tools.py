"""Arithmetic operations."""

from math import isfinite
from typing import Literal, TypedDict


class Calculation(TypedDict):
    result: float


def calculate(
    left: float,
    right: float,
    operation: Literal["add", "subtract", "multiply", "divide"],
) -> Calculation:
    """Apply an arithmetic operation to two finite numbers in left-to-right order."""
    if not isfinite(left) or not isfinite(right):
        raise ValueError("Both operands must be finite")

    match operation:
        case "add":
            result = left + right
        case "subtract":
            result = left - right
        case "multiply":
            result = left * right
        case "divide":
            if right == 0:
                raise ValueError("Cannot divide by zero")
            result = left / right
        case _:
            raise ValueError(f"Unknown operation: {operation}")

    if not isfinite(result):
        raise ValueError("Result is outside the supported numeric range")
    return {"result": result}
