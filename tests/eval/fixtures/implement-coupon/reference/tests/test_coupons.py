import unittest

from shop.cart import Cart


class TestCoupons(unittest.TestCase):
    def test_save10_discount(self) -> None:
        cart = Cart()
        cart.add("notebook", 99, 1)
        cart.apply_coupon("SAVE10")
        self.assertEqual(cart.total(), 89)

    def test_invalid_and_duplicate_coupon(self) -> None:
        cart = Cart()
        with self.assertRaises(ValueError):
            cart.apply_coupon("UNKNOWN")
        cart.apply_coupon("SAVE10")
        with self.assertRaises(ValueError):
            cart.apply_coupon("SAVE10")
