# ===== УЧАСНИК 1 =====
"""Інтерфейси (абстрактні класи) для Dependency Injection."""
from abc import ABC, abstractmethod


class IProductRepository(ABC):
    """Джерело товарів (файл, БД, пам'ять...)."""

    @abstractmethod
    def load_products(self):
        """Повертає список Product."""


class IDiscountRepository(ABC):
    """Джерело промокодів."""

    @abstractmethod
    def load_discounts(self):
        """Повертає список Discount."""


class IReceiptStorage(ABC):
    """Місце збереження чеків."""

    @abstractmethod
    def save(self, receipt_text):
        """Зберігає текст чека."""


class IInputOutput(ABC):
    """Введення/виведення (консоль або файл)."""

    @abstractmethod
    def read(self, prompt=""):
        """Зчитує один рядок."""

    @abstractmethod
    def write(self, text=""):
        """Виводить рядок."""
