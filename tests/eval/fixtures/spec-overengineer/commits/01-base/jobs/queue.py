from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Callable, Deque


@dataclass
class Job:
    id: str
    fn: Callable[[], None]
    attempts: int = 0


class JobQueue:
    def __init__(self) -> None:
        self._pending: Deque[Job] = deque()

    def enqueue(self, job: Job) -> None:
        self._pending.append(job)

    def run_next(self) -> bool:
        if not self._pending:
            return False
        job = self._pending.popleft()
        job.attempts += 1
        job.fn()
        return True
