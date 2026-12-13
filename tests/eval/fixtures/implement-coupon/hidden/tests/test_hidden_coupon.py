import unittest

from shop.cart import Cart


class TestHiddenCoupon(unittest.TestCase):
    def test_save10_floor_rounding(self) -> None:
        cart = Cart()
        cart.add("mug", 95, 1)
        cart.apply_coupon("SAVE10")
        self.assertEqual(cart.total(), 85)

    def test_unknown_code_raises(self) -> None:
        cart = Cart()
        with self.assertRaises(ValueError):
            cart.apply_coupon("NOPE")

    def test_second_coupon_raises(self) -> None:
        cart = Cart()
        cart.apply_coupon("SAVE10")
        with self.assertRaises(ValueError):
            cart.apply_coupon("SAVE10")

    def test_empty_cart_with_coupon(self) -> None:
        cart = Cart()
        cart.apply_coupon("SAVE10")
        self.assertEqual(cart.total(), 0)
