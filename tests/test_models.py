# ===== УЧАСНИК 1 =====
import unittest

from exceptions import InsufficientFundsError, OutOfStockError
from models import Customer, Discount, Product


class TestProduct(unittest.TestCase):
    def setUp(self):
        self.product = Product(1, "Молоко", "Молочні", 45.0, 10)

    def test_update_stock_ok(self):
        self.product.update_stock(-3)
        self.assertEqual(self.product.quantity, 7)

    def test_update_stock_not_enough(self):
        with self.assertRaises(OutOfStockError):
            self.product.update_stock(-11)
        self.assertEqual(self.product.quantity, 10)

    def test_negative_price(self):
        with self.assertRaises(ValueError):
            Product(2, "X", "Y", -1, 1)


class TestDiscount(unittest.TestCase):
    def test_valid(self):
        d = Discount("START15", 15, 300)
        self.assertTrue(d.is_valid("start15", 300))

    def test_too_small_total(self):
        self.assertFalse(Discount("START15", 15, 300).is_valid("START15", 299))

    def test_inactive(self):
        self.assertFalse(Discount("OLD", 20, 0, active=False).is_valid("OLD", 1000))

    def test_apply(self):
        self.assertAlmostEqual(Discount("A", 10, 0).apply(200), 180)


class TestCustomer(unittest.TestCase):
    def test_withdraw_ok(self):
        c = Customer("Іван", 100)
        c.withdraw_balance(40)
        self.assertEqual(c.balance, 60)

    def test_withdraw_too_much(self):
        with self.assertRaises(InsufficientFundsError):
            Customer("Іван", 10).withdraw_balance(50)

    def test_add_to_cart_merges(self):
        c = Customer("Іван", 100)
        p = Product(1, "Хліб", "Випічка", 28, 5)
        c.add_to_cart(p, 1)
        c.add_to_cart(p, 2)
        self.assertEqual(c.cart, [(p, 3)])


if __name__ == "__main__":
    unittest.main()
