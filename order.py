# ===== УЧАСНИК 2 =====
"""Замовлення."""
import logging

from exceptions import InsufficientFundsError, InvalidDiscountError, OutOfStockError

logger = logging.getLogger(__name__)


class Order:
    def __init__(self, customer):
        self.customer = customer
        self.items = []  # список кортежів (product, quantity)
        self.discount = None

    def add_product(self, product, quantity):
        if quantity <= 0:
            raise ValueError("Кількість має бути більшою за 0.")
        if product.quantity < quantity:
            raise OutOfStockError(f"Недостатньо товару на складі. Доступно: {product.quantity} шт.")
        for i, (item, qty) in enumerate(self.items):
            if item.code == product.code:
                self.items[i] = (item, qty + quantity)
                break
        else:
            self.items.append((product, quantity))
        self.customer.add_to_cart(product, quantity)
        logger.info("У замовлення додано %s x%d", product.name, quantity)

    def get_subtotal(self):
        return sum(product.price * qty for product, qty in self.items)

    def apply_discount(self, discount, user_code):
        if discount is None or not discount.is_valid(user_code, self.get_subtotal()):
            logger.warning("Промокод '%s' не застосовано", user_code)
            raise InvalidDiscountError("Промокод не застосовано (невірний код, неактивний або сума замала).")
        self.discount = discount
        logger.info("Застосовано промокод %s", discount.code)

    def get_total(self):
        subtotal = self.get_subtotal()
        if self.discount and self.discount.is_valid(self.discount.code, subtotal):
            return self.discount.apply(subtotal)
        return subtotal

    def summary(self):
        lines = ["", "=== Поточне замовлення ==="]
        if not self.items:
            lines.append("Кошик порожній.")
            return "\n".join(lines)
        for product, qty in self.items:
            lines.append(f"- {product.name} x{qty} = {product.price * qty:.2f} грн")
        subtotal, total = self.get_subtotal(), self.get_total()
        lines.append(f"Сума без знижки: {subtotal:.2f} грн")
        if self.discount and total < subtotal:
            lines.append(f"Промокод {self.discount.code} (-{self.discount.percent}%): -{subtotal - total:.2f} грн")
        lines.append(f"До сплати: {total:.2f} грн")
        return "\n".join(lines)

    def pay(self):
        """Оплачує замовлення. Повертає текст чека або кидає ShopError."""
        total = self.get_total()

        if self.customer.balance < total:
            raise InsufficientFundsError(
                f"Недостатньо коштів! Потрібно {total:.2f} грн, "
                f"а на балансі {self.customer.balance:.2f} грн."
            )
        for product, qty in self.items:
            if product.quantity < qty:
                raise OutOfStockError(f"Не вистачає товару «{product.name}» на складі.")

        for product, qty in self.items:
            product.update_stock(-qty)
        self.customer.withdraw_balance(total)
        self.customer.clear_cart()
        logger.info("Замовлення оплачено: %s, %.2f грн", self.customer.name, total)
        return self.build_receipt(total)

    def build_receipt(self, total):
        subtotal = self.get_subtotal()
        lines = [
            "=" * 36,
            "            ФІСКАЛЬНИЙ ЧЕК",
            "=" * 36,
            f"Покупець: {self.customer.name}",
            "-" * 36,
        ]
        for product, qty in self.items:
            lines.append(f"{product.name} ({qty} шт. x {product.price:.2f}) — {product.price * qty:.2f} грн")
        lines.append("-" * 36)
        lines.append(f"Разом: {subtotal:.2f} грн")
        if self.discount and total < subtotal:
            lines.append(f"Знижка ({self.discount.code}, -{self.discount.percent}%): -{subtotal - total:.2f} грн")
        lines.append(f"СПЛАЧЕНО: {total:.2f} грн")
        lines.append(f"Залишок балансу: {self.customer.balance:.2f} грн")
        lines.append("=" * 36)
        return "\n".join(lines)
