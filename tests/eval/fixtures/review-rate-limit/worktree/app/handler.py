from __future__ import annotations

from typing import Any

from app.limiter import RateLimiter
from app.serialize import user_payload
from app.users import UserRepo, fetch_user


async def handle(raw: Any, limiter: RateLimiter, repo: UserRepo) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("payload must be an object")
    ip = raw.get("ip")
    user_id = raw.get("user_id")
    if not isinstance(ip, str) or not ip:
        raise ValueError("ip must be a non-empty string")
    if not isinstance(user_id, str) or not user_id:
        raise ValueError("user_id must be a non-empty string")
    if not await limiter.allow(ip):
        return {"status": 429}
    user = fetch_user(repo, user_id)
    return {"status": 200, "user": user_payload(user)}
