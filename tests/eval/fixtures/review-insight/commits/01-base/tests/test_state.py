import unittest

from orders.state import Order


class OrderStateTests(unittest.TestCase):
    def test_init(self) -> None:
        order = Order("ord-1")
        self.assertEqual(order.order_id, "ord-1")


if __name__ == "__main__":
    unittest.main()
