# ===== ЛР4: УЧАСНИК 1 (+ вставка УЧАСНИКА 2) =====
"""Логіка обробки веб-запитів.

Кожен метод приймає дані запиту (dict із JSON) і повертає dict,
який сервер відправляє клієнту як JSON.
"""
import logging

from exceptions import ShopError
from models import Customer
from order import Order
from supermarket import Supermarket

logger = logging.getLogger(__name__)


class WebShopService:
    def __init__(self, store: Supermarket):
        self.store = store
        self.store.load_data()
        self.customer = None
        self.order = None

    # ---------- допоміжні ----------
    def _require_customer(self):
        if self.customer is None:
            raise ShopError("Спочатку зареєструйтеся.")

    @staticmethod
    def _product_to_dict(p):
        return {
            "code": p.code,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "quantity": p.quantity,
            "description": p.description,
        }

    # ---------- GET ----------
    def get_products(self):
        return {"products": [self._product_to_dict(p) for p in self.store.products]}

    def get_discounts(self):
        return {
            "discounts": [
                {
                    "code": d.code,
                    "percent": d.percent,
                    "min_total": d.min_total,
                    "active": d.active,
                    "description": d.description,
                }
                for d in self.store.discounts
            ]
        }

    def get_balance(self):
        if self.customer is None:
            return {"registered": False}
        return {
            "registered": True,
            "name": self.customer.name,
            "balance": round(self.customer.balance, 2),
        }

    def get_order(self):
        self._require_customer()
        items = [
            {
                "code": p.code,
                "name": p.name,
                "price": p.price,
                "quantity": qty,
                "sum": round(p.price * qty, 2),
            }
            for p, qty in self.order.items
        ]
        subtotal = self.order.get_subtotal()
        total = self.order.get_total()
        discount = None
        if self.order.discount and total < subtotal:
            discount = {"code": self.order.discount.code, "percent": self.order.discount.percent}
        return {
            "items": items,
            "subtotal": round(subtotal, 2),
            "total": round(total, 2),
            "discount": discount,
        }

    # ---------- POST ----------
    def register(self, data):
        name = str(data.get("name", "")).strip() or "Покупець"
        try:
            balance = float(data.get("balance"))
        except (TypeError, ValueError):
            raise ValueError("Баланс має бути числом.")
        self.customer = Customer(name, balance)
        self.store.add_customer(self.customer)
        self.order = Order(self.customer)
        logger.info("WEB: зареєстровано %s, баланс %.2f", name, balance)
        return {"message": f"Вітаємо, {name}!", **self.get_balance()}

    def add_to_cart(self, data):
        self._require_customer()
        try:
            code = int(data.get("code"))
            qty = int(data.get("quantity"))
        except (TypeError, ValueError):
            raise ValueError("Код і кількість мають бути цілими числами.")
        product = self.store.find_product_by_code(code)
        self.order.add_product(product, qty)
        return {"message": f"Додано: {product.name} x{qty}.", "order": self.get_order()}

    # ===== УЧАСНИК 2: ВСТАВИТИ КОД ТУТ (методи apply_promo і checkout) =====

    # ===== КІНЕЦЬ ВСТАВКИ УЧАСНИКА 2 =====
