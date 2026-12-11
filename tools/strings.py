"""String transformations."""

from typing import Literal, TypedDict


class TextResult(TypedDict):
    text: str


def change_case(text: str, style: Literal["lower", "upper", "title", "casefold"]) -> TextResult:
    """Change the case of Unicode text. Use casefold for caseless comparisons."""
    transforms = {
        "lower": str.lower,
        "upper": str.upper,
        "title": str.title,
        "casefold": str.casefold,
    }
    return {"text": transforms[style](text)}


def replace_text(text: str, search: str, replacement: str) -> TextResult:
    """Replace all case-sensitive occurrences of a nonempty literal substring."""
    if not search:
        raise ValueError("Search text must be nonempty")
    return {"text": text.replace(search, replacement)}
