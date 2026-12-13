import unittest

from shop.cart import Cart


class CartTests(unittest.TestCase):
    def test_total(self) -> None:
        cart = Cart()
        cart.add("apple", 150, 2)
        cart.add("bread", 300, 1)
        self.assertEqual(cart.total(), 600)


if __name__ == "__main__":
    unittest.main()
