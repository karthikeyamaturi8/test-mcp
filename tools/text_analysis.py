"""Basic text metrics and word frequencies."""

import re
from collections import Counter
from typing import TypedDict


class TextAnalysis(TypedDict):
    characters: int
    lines: int
    words: int
    frequencies: dict[str, int]


def analyze_text(text: str) -> TextAnalysis:
    """Count Unicode characters, lines, and alphanumeric words, with case-insensitive word frequencies."""
    words = re.findall(r"[^\W_]+", text)
    return {
        "characters": len(text),
        "lines": len(text.splitlines()),
        "words": len(words),
        "frequencies": dict(Counter(word.casefold() for word in words)),
    }
