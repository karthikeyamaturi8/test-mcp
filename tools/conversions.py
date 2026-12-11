"""Length unit conversions."""

from math import isfinite
from typing import Literal, TypedDict


LengthUnit = Literal["mm", "cm", "m", "km", "in", "ft", "mi"]
METERS_PER_UNIT = {
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "km": 1000.0,
    "in": 0.0254,
    "ft": 0.3048,
    "mi": 1609.344,
}


class LengthResult(TypedDict):
    value: float
    unit: LengthUnit


def convert_length(value: float, from_unit: LengthUnit, to_unit: LengthUnit) -> LengthResult:
    """Convert a finite length between millimeters, centimeters, meters, kilometers, inches, feet, or miles."""
    if not isfinite(value):
        raise ValueError("Length must be finite")
    converted = value * (METERS_PER_UNIT[from_unit] / METERS_PER_UNIT[to_unit])
    if not isfinite(converted):
        raise ValueError("Converted length is outside the supported numeric range")
    return {"value": converted, "unit": to_unit}
