# ===== УЧАСНИК 2 =====
"""Супермаркет. Залежності передаються через конструктор (DI)."""
import logging

from exceptions import ProductNotFoundError
from interfaces import IDiscountRepository, IProductRepository, IReceiptStorage

logger = logging.getLogger(__name__)


class Supermarket:
    def __init__(self, name, product_repo: IProductRepository,
                 discount_repo: IDiscountRepository, receipt_storage: IReceiptStorage):
        self.name = name
        self.product_repo = product_repo
        self.discount_repo = discount_repo
        self.receipt_storage = receipt_storage
        self.products = []
        self.discounts = []
        self.customers = []
        self.orders = []

    def load_data(self):
        self.products = self.product_repo.load_products()
        self.discounts = self.discount_repo.load_discounts()
        logger.info("Завантажено %d товарів і %d промокодів", len(self.products), len(self.discounts))

    def add_customer(self, customer):
        self.customers.append(customer)

    def add_order(self, order, receipt_text):
        self.orders.append(order)
        self.receipt_storage.save(receipt_text)

    def find_product_by_code(self, code):
        for product in self.products:
            if product.code == code:
                return product
        raise ProductNotFoundError("Товар із таким кодом не знайдено.")

    def find_discount_by_code(self, code):
        for discount in self.discounts:
            if discount.code.lower() == code.strip().lower():
                return discount
        return None

    def catalog_text(self):
        lines = [f"\n=== Каталог супермаркету «{self.name}» ==="]
        if not self.products:
            lines.append("Товарів поки немає.")
        lines += [p.info() for p in self.products]
        return "\n".join(lines)

    def discounts_text(self):
        lines = ["\n=== Доступні промокоди ==="]
        if not self.discounts:
            lines.append("Промокодів немає.")
        for d in self.discounts:
            status = "активний" if d.active else "неактивний"
            lines.append(
                f"Код: {d.code} | Знижка: {d.percent}% | Мін. сума: {d.min_total} грн | "
                f"Статус: {status} | {d.description}"
            )
        return "\n".join(lines)
