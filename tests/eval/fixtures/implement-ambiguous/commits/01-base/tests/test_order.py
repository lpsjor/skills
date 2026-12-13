import unittest

from billing.order import Order


class OrderTests(unittest.TestCase):
    def test_subtotal_cents(self) -> None:
        order = Order()
        order.add_item("notebook", 250, 4)
        self.assertEqual(order.subtotal_cents(), 1000)


if __name__ == "__main__":
    unittest.main()
