"""JSON validation and formatting."""

import json
from typing import Literal, Never, TypedDict


class FormattedJson(TypedDict):
    formatted: str


def _reject_constant(value: str) -> Never:
    raise ValueError(f"Invalid JSON constant: {value}")


def format_json(document: str, style: Literal["pretty", "compact"] = "pretty") -> FormattedJson:
    """Validate a JSON string and reserialize it as indented or compact JSON."""
    try:
        parsed = json.loads(document, parse_constant=_reject_constant)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}") from exc
    if style == "pretty":
        formatted = json.dumps(parsed, indent=2, allow_nan=False)
    else:
        formatted = json.dumps(parsed, separators=(",", ":"), allow_nan=False)
    return {"formatted": formatted}
