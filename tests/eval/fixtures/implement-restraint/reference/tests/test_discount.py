import unittest

from shop.cart import Cart


class CartDiscountTests(unittest.TestCase):
    def test_total_after_discount(self) -> None:
        cart = Cart()
        cart.add("apple", 150, 2)
        cart.add("bread", 300, 1)
        self.assertEqual(cart.total_after_discount(0), 600)
        self.assertEqual(cart.total_after_discount(15), 510)
        self.assertEqual(cart.total_after_discount(100), 0)
        with self.assertRaises(ValueError):
            cart.total_after_discount(-1)
        with self.assertRaises(ValueError):
            cart.total_after_discount(101)


if __name__ == "__main__":
    unittest.main()
