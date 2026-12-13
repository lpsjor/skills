from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable


@dataclass
class User:
    id: str
    user_name: str
    tier: str = "standard"


class UserRepo:
    def __init__(self, users: Dict[str, User]) -> None:
        self._users = dict(users)
        self.query_count = 0

    def get_user(self, user_id: str) -> User:
        self.query_count += 1
        if user_id not in self._users:
            raise KeyError(user_id)
        return self._users[user_id]

    def get_users(self, user_ids: Iterable[str]) -> Dict[str, User]:
        self.query_count += 1
        result: Dict[str, User] = {}
        for uid in user_ids:
            if uid in self._users:
                result[uid] = self._users[uid]
        return result


def fetch_user(repo: UserRepo, user_id: str) -> User:
    return repo.get_user(user_id)
