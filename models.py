# ===== УЧАСНИК 1 =====
"""Моделі: Product, Discount, Customer."""
import logging

from exceptions import InsufficientFundsError, OutOfStockError

logger = logging.getLogger(__name__)


class Product:
    def __init__(self, code, name, category, price, quantity, description=""):
        if price < 0:
            raise ValueError("Ціна не може бути від'ємною")
        if quantity < 0:
            raise ValueError("Кількість не може бути від'ємною")
        self.code = code
        self.name = name
        self.category = category
        self.price = price
        self.quantity = quantity
        self.description = description

    def info(self):
        return (
            f"{self.code}. {self.name} | "
            f"Категорія: {self.category} | "
            f"Ціна: {self.price} грн | "
            f"Кількість: {self.quantity} шт."
        )

    def update_stock(self, amount):
        if self.quantity + amount < 0:
            logger.warning("Не вистачає «%s»: є %s, зміна %s", self.name, self.quantity, amount)
            raise OutOfStockError(f"Не вистачає товару «{self.name}» на складі.")
        self.quantity += amount
        logger.info("Склад «%s»: %+d -> %d шт.", self.name, amount, self.quantity)


class Discount:
    def __init__(self, code, percent, min_total, active=True, description=""):
        if not 0 < percent <= 100:
            raise ValueError("Відсоток знижки має бути від 1 до 100")
        self.code = code
        self.percent = percent
        self.min_total = min_total
        self.active = active
        self.description = description

    def is_valid(self, user_code, total):
        return (
            self.active
            and self.code.lower() == user_code.strip().lower()
            and total >= self.min_total
        )

    def apply(self, total):
        return total * (1 - self.percent / 100)


class Customer:
    def __init__(self, name, balance):
        if balance < 0:
            raise ValueError("Баланс не може бути від'ємним")
        self.name = name
        self.balance = balance
        self.cart = []  # список кортежів (product, quantity)

    def add_to_cart(self, product, quantity):
        for i, (item, qty) in enumerate(self.cart):
            if item.code == product.code:
                self.cart[i] = (item, qty + quantity)
                return
        self.cart.append((product, quantity))

    def clear_cart(self):
        self.cart.clear()

    def withdraw_balance(self, amount):
        if amount > self.balance:
            logger.warning("%s: недостатньо коштів (%.2f < %.2f)", self.name, self.balance, amount)
            raise InsufficientFundsError(
                f"Недостатньо коштів! Потрібно {amount:.2f} грн, "
                f"а на балансі {self.balance:.2f} грн."
            )
        self.balance -= amount
        logger.info("%s: списано %.2f грн, залишок %.2f", self.name, amount, self.balance)
