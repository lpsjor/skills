import unittest

from ledger.cli import summarize_batch
from ledger.summary import Ledger, fee_for_tier


class LedgerSummaryTests(unittest.TestCase):
    def test_add_remove_and_total(self) -> None:
        ledger = Ledger()
        ledger.add("a", 500, "standard")
        ledger.add("b", 300, "free")
        self.assertEqual(ledger.total_cents(), 750)
        self.assertTrue(ledger.remove("a"))
        self.assertEqual(ledger.total_cents(), 300)

    def test_tiers_and_batch(self) -> None:
        self.assertEqual(fee_for_tier("enterprise"), 150)
        with self.assertRaises(ValueError):
            fee_for_tier("unknown")
        self.assertEqual(summarize_batch([("x", 200, "starter")]), 175)


if __name__ == "__main__":
    unittest.main()
