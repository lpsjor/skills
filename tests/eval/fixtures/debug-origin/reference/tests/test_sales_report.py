import unittest

from app.parse import parse_amount, parse_qty
from app.report import compute_total


class TestSalesReport(unittest.TestCase):
    def test_grouped_numbers(self) -> None:
        self.assertEqual(parse_amount("1,200"), 1200)
        self.assertEqual(parse_qty("1,000"), 1000)
        self.assertEqual(compute_total("data/sales.csv"), 5600)
