import unittest

from shop.cart import Cart


class TestCart(unittest.TestCase):
    def test_total(self) -> None:
        cart = Cart()
        cart.add("pen", 250, 2)
        self.assertEqual(cart.total(), 500)
