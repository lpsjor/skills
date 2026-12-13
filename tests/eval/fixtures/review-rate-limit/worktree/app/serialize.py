from __future__ import annotations

from app.users import User


def user_payload(user: User) -> dict:
    return {
        "user_name": user.user_name,
        "name": user.user_name,
        "tier": user.tier,
        "schema_version": 2,
    }
