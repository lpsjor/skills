from __future__ import annotations

from jobs.queue import JobQueue


def drain(queue: JobQueue) -> int:
    processed = 0
    while queue.run_next():
        processed += 1
    return processed
