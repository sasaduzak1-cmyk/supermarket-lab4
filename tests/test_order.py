# ===== УЧАСНИК 2 =====
import os
import tempfile
import unittest

from exceptions import (DataLoadError, InsufficientFundsError, InvalidDiscountError,
                        OutOfStockError, ProductNotFoundError)
from interfaces import IDiscountRepository, IProductRepository, IReceiptStorage
from models import Customer, Discount, Product
from order import Order
from repository import JsonProductRepository
from supermarket import Supermarket


# --- Фейкові реалізації інтерфейсів (показують DI) ---
class FakeProductRepo(IProductRepository):
    def load_products(self):
        return [Product(1, "Молоко", "Молочні", 100.0, 5)]


class FakeDiscountRepo(IDiscountRepository):
    def load_discounts(self):
        return [Discount("TEN", 10, 100)]


class FakeReceiptStorage(IReceiptStorage):
    def __init__(self):
        self.saved = []

    def save(self, receipt_text):
        self.saved.append(receipt_text)


class TestOrder(unittest.TestCase):
    def setUp(self):
        self.product = Product(1, "Молоко", "Молочні", 100.0, 5)
        self.customer = Customer("Олег", 1000)
        self.order = Order(self.customer)

    def test_subtotal(self):
        self.order.add_product(self.product, 3)
        self.assertEqual(self.order.get_subtotal(), 300)

    def test_add_more_than_stock(self):
        with self.assertRaises(OutOfStockError):
            self.order.add_product(self.product, 6)

    def test_discount(self):
        self.order.add_product(self.product, 2)
        self.order.apply_discount(Discount("TEN", 10, 100), "ten")
        self.assertAlmostEqual(self.order.get_total(), 180)

    def test_invalid_discount(self):
        self.order.add_product(self.product, 1)
        with self.assertRaises(InvalidDiscountError):
            self.order.apply_discount(Discount("TEN", 10, 500), "TEN")

    def test_pay_ok(self):
        self.order.add_product(self.product, 2)
        receipt = self.order.pay()
        self.assertIn("ФІСКАЛЬНИЙ ЧЕК", receipt)
        self.assertEqual(self.customer.balance, 800)
        self.assertEqual(self.product.quantity, 3)

    def test_pay_no_money(self):
        poor = Order(Customer("Бідний", 50))
        poor.add_product(self.product, 1)
        with self.assertRaises(InsufficientFundsError):
            poor.pay()
        self.assertEqual(self.product.quantity, 5)


class TestSupermarket(unittest.TestCase):
    def setUp(self):
        self.storage = FakeReceiptStorage()
        self.store = Supermarket("Тест", FakeProductRepo(), FakeDiscountRepo(), self.storage)
        self.store.load_data()

    def test_find_product(self):
        self.assertEqual(self.store.find_product_by_code(1).name, "Молоко")

    def test_product_not_found(self):
        with self.assertRaises(ProductNotFoundError):
            self.store.find_product_by_code(99)

    def test_receipt_saved(self):
        self.store.add_order(object(), "ЧЕК")
        self.assertEqual(self.storage.saved, ["ЧЕК"])


class TestJsonRepository(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(DataLoadError):
            JsonProductRepository("no_such_file.json").load_products()

    def test_bad_json(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            f.write("{bad json")
        try:
            with self.assertRaises(DataLoadError):
                JsonProductRepository(f.name).load_products()
        finally:
            os.remove(f.name)


if __name__ == "__main__":
    unittest.main()
