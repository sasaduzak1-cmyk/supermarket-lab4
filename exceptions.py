# ===== УЧАСНИК 1 =====
"""Власні винятки програми."""


class ShopError(Exception):
    """Базовий виняток супермаркету."""


class OutOfStockError(ShopError):
    """Недостатньо товару на складі."""


class InsufficientFundsError(ShopError):
    """Недостатньо коштів на балансі."""


class ProductNotFoundError(ShopError):
    """Товар не знайдено."""


class InvalidDiscountError(ShopError):
    """Промокод недійсний."""


class DataLoadError(ShopError):
    """Помилка завантаження даних із файлу."""


class InputExhaustedError(ShopError):
    """У вхідному файлі закінчилися команди."""
