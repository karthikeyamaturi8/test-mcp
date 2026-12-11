"""In-memory fictional user records."""

from typing import TypedDict


class MockUser(TypedDict):
    user_id: str
    name: str
    email: str


class MockUserIds(TypedDict):
    user_ids: list[str]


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
