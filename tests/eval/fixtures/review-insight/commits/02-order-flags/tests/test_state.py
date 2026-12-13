import unittest

from orders.state import Order


class OrderStateTests(unittest.TestCase):
    def test_pay_and_refund(self) -> None:
        order = Order("ord-1")
        order.pay()
        self.assertTrue(order.is_paid)
        order.refund()
        self.assertTrue(order.is_refunded)

    def test_cancel(self) -> None:
        order = Order("ord-2")
        order.cancel()
        self.assertTrue(order.is_cancelled)


if __name__ == "__main__":
    unittest.main()
