import unittest

from billing.invoice import Invoice


class TestInvoice(unittest.TestCase):
    def test_subtotal(self) -> None:
        inv = Invoice()
        inv.add_line("cable", 450, 2)
        self.assertEqual(inv.subtotal(), 900)
