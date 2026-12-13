import unittest

from shop.cart import Cart


class HiddenDiscountTests(unittest.TestCase):
    def test_discount_percentages(self) -> None:
        cart = Cart()
        cart.add("apple", 150, 2)
        cart.add("bread", 300, 1)
        self.assertEqual(cart.total_after_discount(0), 600)
        self.assertEqual(cart.total_after_discount(15), 510)
        self.assertEqual(cart.total_after_discount(100), 0)

    def test_floor_remainder(self) -> None:
        cart = Cart()
        cart.add("pen", 101, 1)
        self.assertEqual(cart.total_after_discount(10), 90)

    def test_invalid_discount_raises(self) -> None:
        cart = Cart()
        cart.add("apple", 100, 1)
        with self.assertRaises(ValueError):
            cart.total_after_discount(-1)
        with self.assertRaises(ValueError):
            cart.total_after_discount(101)


if __name__ == "__main__":
    unittest.main()
