# ===== УЧАСНИК 3 =====
"""Меню програми. Магазин і ввід/вивід інжектуються ззовні (DI)."""
import logging

from exceptions import InputExhaustedError, ShopError
from interfaces import IInputOutput
from models import Customer
from order import Order
from supermarket import Supermarket

logger = logging.getLogger(__name__)

MENU = """
=== МЕНЮ СУПЕРМАРКЕТУ ===
1. Показати товари
2. Показати промокоди
3. Додати товар у замовлення
4. Переглянути замовлення
5. Застосувати промокод
6. Оплатити замовлення та отримати чек
7. Перевірити баланс
0. Вихід"""


class Simulation:
    def __init__(self, store: Supermarket, io: IInputOutput):
        self.store = store
        self.io = io
        self.customer = None
        self.current_order = None

    def register_customer(self):
        self.io.write("\n=== Реєстрація покупця ===")
        name = self.io.read("Введіть ім'я покупця: ").strip() or "Покупець"
        while True:
            try:
                balance = float(self.io.read("Введіть баланс (грн): "))
                self.customer = Customer(name, balance)
                break
            except ValueError as e:
                self.io.write(f"Помилка: {e}" if "від'ємним" in str(e) else "Введіть коректне число.")
        self.store.add_customer(self.customer)
        self.current_order = Order(self.customer)
        logger.info("Зареєстровано покупця %s, баланс %.2f", name, balance)

    def add_item_to_order(self):
        self.io.write(self.store.catalog_text())
        try:
            code = int(self.io.read("\nВведіть код товару: "))
            qty = int(self.io.read("Введіть кількість: "))
        except ValueError:
            self.io.write("Потрібно ввести цілі числа.")
            return
        product = self.store.find_product_by_code(code)
        self.current_order.add_product(product, qty)
        self.io.write(f"Додано: {product.name} x{qty}.")

    def apply_promo(self):
        if not self.current_order.items:
            self.io.write("Спочатку додайте товар у замовлення.")
            return
        self.io.write(self.store.discounts_text())
        code = self.io.read("\nВведіть промокод: ").strip()
        discount = self.store.find_discount_by_code(code)
        self.current_order.apply_discount(discount, code)
        self.io.write(f"Промокод {discount.code} застосовано (-{discount.percent}%).")

    def checkout(self):
        if not self.current_order.items:
            self.io.write("Кошик порожній.")
            return
        receipt = self.current_order.pay()
        self.io.write("\n" + receipt)
        self.store.add_order(self.current_order, receipt)
        self.current_order = Order(self.customer)

    def handle_choice(self, choice):
        """Повертає False, якщо треба вийти."""
        actions = {
            "1": lambda: self.io.write(self.store.catalog_text()),
            "2": lambda: self.io.write(self.store.discounts_text()),
            "3": self.add_item_to_order,
            "4": lambda: self.io.write(self.current_order.summary()),
            "5": self.apply_promo,
            "6": self.checkout,
            "7": lambda: self.io.write(
                f"Баланс ({self.customer.name}): {self.customer.balance:.2f} грн."),
        }
        if choice == "0":
            self.io.write("Вихід із програми.")
            return False
        action = actions.get(choice)
        if action is None:
            self.io.write("Невірний пункт меню.")
            return True
        try:
            action()
        except InputExhaustedError:
            raise
        except (ShopError, ValueError) as e:
            logger.warning("Помилка дії %s: %s", choice, e)
            self.io.write(str(e))
        return True

    def run(self):
        logger.info("Старт симуляції")
        try:
            self.store.load_data()
            self.register_customer()
            while self.handle_choice(self.io.read(MENU + "\nВаш вибір: ").strip()):
                pass
        except InputExhaustedError:
            self.io.write("Вхідні команди закінчилися. Завершення.")
            logger.info("Вхідний файл вичерпано")
        except ShopError as e:
            self.io.write(f"Критична помилка: {e}")
            logger.critical("Критична помилка: %s", e)
        logger.info("Кінець симуляції")
