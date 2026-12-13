import unittest

from app.parse import parse_amount, parse_qty


class TestParse(unittest.TestCase):
    def test_plain_ints(self) -> None:
        self.assertEqual(parse_amount("100"), 100)
        self.assertEqual(parse_qty("5"), 5)
