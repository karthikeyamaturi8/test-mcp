"""Random integers and UUIDs."""

from random import Random
from typing import TypedDict
from uuid import uuid4


class IntegerBatch(TypedDict):
    values: list[int]


class UuidBatch(TypedDict):
    uuids: list[str]


def random_integers(minimum: int, maximum: int, count: int = 1, seed: int | None = None) -> IntegerBatch:
    """Draw 1 to 1000 integers from an inclusive range, with replacement and an optional reproducible seed."""
    if minimum > maximum:
        raise ValueError("Minimum must be less than or equal to maximum")
    if not 1 <= count <= 1000:
        raise ValueError("Count must be between 1 and 1000")
    rng = Random(seed)
    return {"values": [rng.randint(minimum, maximum) for _ in range(count)]}


def generate_uuids(count: int = 1) -> UuidBatch:
    """Generate 1 to 1000 random version 4 UUID strings."""
    if not 1 <= count <= 1000:
        raise ValueError("Count must be between 1 and 1000")
    return {"uuids": [str(uuid4()) for _ in range(count)]}
