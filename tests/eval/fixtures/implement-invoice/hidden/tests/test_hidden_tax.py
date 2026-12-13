import unittest

from billing.invoice import Invoice


class TestHiddenTax(unittest.TestCase):
    def test_ca_floor_rounding(self) -> None:
        inv = Invoice()
        inv.add_line("adapter", 1001, 1)
        self.assertEqual(inv.total_with_tax("CA"), 1083)

    def test_ny_tax(self) -> None:
        inv = Invoice()
        inv.add_line("hub", 500, 1)
        self.assertEqual(inv.total_with_tax("NY"), 540)

    def test_unknown_state_raises_key_error(self) -> None:
        inv = Invoice()
        inv.add_line("hub", 500, 1)
        with self.assertRaises(KeyError):
            inv.total_with_tax("TX")

    def test_empty_invoice_valid_state(self) -> None:
        inv = Invoice()
        self.assertEqual(inv.total_with_tax("CA"), 0)
