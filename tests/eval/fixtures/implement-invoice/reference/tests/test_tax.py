import unittest

from billing.invoice import Invoice


class TestTax(unittest.TestCase):
    def test_ca_floor_rounding(self) -> None:
        inv = Invoice()
        inv.add_line("adapter", 1001, 1)
        self.assertEqual(inv.total_with_tax("CA"), 1083)

    def test_ny_and_empty(self) -> None:
        inv = Invoice()
        self.assertEqual(inv.total_with_tax("CA"), 0)
        inv.add_line("hub", 500, 1)
        self.assertEqual(inv.total_with_tax("NY"), 540)

    def test_unknown_state_raises(self) -> None:
        inv = Invoice()
        with self.assertRaises(KeyError):
            inv.total_with_tax("TX")
