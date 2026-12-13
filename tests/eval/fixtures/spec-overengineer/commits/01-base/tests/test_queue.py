import unittest

from app.worker import drain
from jobs.queue import Job, JobQueue


class TestJobQueue(unittest.TestCase):
    def test_drain(self) -> None:
        ran = []
        queue = JobQueue()
        queue.enqueue(Job("j1", lambda: ran.append("j1")))
        self.assertEqual(drain(queue), 1)
        self.assertEqual(ran, ["j1"])
