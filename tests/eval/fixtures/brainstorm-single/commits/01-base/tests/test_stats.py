import unittest

from logs.stats import Record, load_records


class LogStatsTests(unittest.TestCase):
    def test_load_records(self) -> None:
        records = load_records([("2026-01-01", 100), ("2026-01-01", 50)])
        self.assertEqual(records, [Record("2026-01-01", 100), Record("2026-01-01", 50)])


if __name__ == "__main__":
    unittest.main()
