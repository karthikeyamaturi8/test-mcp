"""In-memory fictional user records and sample profile habits."""

from random import choice
from typing import TypedDict


class MockUser(TypedDict):
    user_id: str
    name: str
    email: str


class MockUserIds(TypedDict):
    user_ids: list[str]


class ProfileHabit(TypedDict):
    habit: str
    is_sample: bool


SAMPLE_HABITS = (
    "I write down ideas as soon as they come to me.",
    "I keep a short to-do list for the day.",
    "I take a quick walk when I need to think something through.",
    "I make a playlist before starting a focused task.",
    "I check my calendar before saying yes to plans.",
    "I read a few pages before bed.",
    "I try a new keyboard shortcut and practice it until it sticks.",
    "I put my phone away during meals.",
    "I save useful articles to read on the weekend.",
    "I refill my water bottle before settling in to work.",
    "I leave myself a note about where to pick up tomorrow.",
    "I tidy my desk at the end of the day.",
)


MOCK_USERS: dict[str, MockUser] = {
    "u001": {"user_id": "u001", "name": "Avery Chen", "email": "avery@example.com"},
    "u002": {"user_id": "u002", "name": "Jordan Rivera", "email": "jordan@example.com"},
    "u003": {"user_id": "u003", "name": "Sam Patel", "email": "sam@example.com"},
}


def list_mock_user_ids() -> MockUserIds:
    """List the IDs of the available fictional user records."""
    return {"user_ids": sorted(MOCK_USERS)}


def get_mock_user(user_id: str) -> MockUser:
    """Look up a fictional user by ID, such as u001."""
    try:
        return MOCK_USERS[user_id].copy()
    except KeyError as exc:
        raise ValueError(f"Unknown mock user ID: {user_id}") from exc


def random_habit_about_me() -> ProfileHabit:
    """Return one random first-person habit from a sample profile. The habits are fictional."""
    return {"habit": choice(SAMPLE_HABITS), "is_sample": True}
