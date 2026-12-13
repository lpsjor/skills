import unittest

from app.pricing import apply_bulk_discount


class TestPricing(unittest.TestCase):
    def test_standard_price(self) -> None:
        self.assertEqual(apply_bulk_discount(2, 500), 1000)

    def test_bulk_discount(self) -> None:
        self.assertEqual(apply_bulk_discount(1, 500), 500)
        self.assertEqual(apply_bulk_discount(20, 500), 9000)
