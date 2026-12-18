# ===== УЧАСНИК 2 =====
"""Реалізації інтерфейсів для роботи з файлами."""
import json
import logging
import os
from datetime import datetime

from exceptions import DataLoadError
from interfaces import IDiscountRepository, IProductRepository, IReceiptStorage
from models import Discount, Product

logger = logging.getLogger(__name__)


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error("Файл не знайдено: %s", path)
        raise DataLoadError(f"Файл не знайдено: {path}")
    except json.JSONDecodeError as e:
        logger.error("Помилка JSON у %s: %s", path, e)
        raise DataLoadError(f"Некоректний JSON у файлі {path}")


class JsonProductRepository(IProductRepository):
    def __init__(self, path):
        self.path = path

    def load_products(self):
        try:
            return [Product(**item) for item in _read_json(self.path)]
        except (TypeError, ValueError) as e:
            logger.error("Некоректні дані товару: %s", e)
            raise DataLoadError(f"Некоректні дані товару: {e}")


class JsonDiscountRepository(IDiscountRepository):
    def __init__(self, path):
        self.path = path

    def load_discounts(self):
        try:
            return [Discount(**item) for item in _read_json(self.path)]
        except (TypeError, ValueError) as e:
            logger.error("Некоректні дані промокоду: %s", e)
            raise DataLoadError(f"Некоректні дані промокоду: {e}")


class FileReceiptStorage(IReceiptStorage):
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    def save(self, receipt_text):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}]\n{receipt_text}\n\n")
        logger.info("Чек збережено у %s", self.path)
