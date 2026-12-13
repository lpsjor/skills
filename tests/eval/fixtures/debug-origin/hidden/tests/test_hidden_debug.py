import unittest

from app.parse import parse_qty
from app.report import compute_total


class TestHiddenDebug(unittest.TestCase):
    def test_sales_total(self) -> None:
        self.assertEqual(compute_total("data/sales.csv"), 5600)

    def test_parse_qty_grouped(self) -> None:
        self.assertEqual(parse_qty("1,000"), 1000)
