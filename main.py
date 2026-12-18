# ===== УЧАСНИК 3 =====
"""Точка входу: тут збираються всі залежності (Composition Root).

Запуск:
    python main.py              -> ввід/вивід із файлів (data/input.txt -> output/output.txt)
    python main.py --console    -> звичайний консольний режим
"""
import argparse
import os

from io_handlers import ConsoleIO, FileIO
from logger_config import setup_logging
from repository import FileReceiptStorage, JsonDiscountRepository, JsonProductRepository
from simulation import Simulation
from supermarket import Supermarket


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))  # шляхи відносно папки проєкту

    parser = argparse.ArgumentParser(description="Симуляція супермаркету")
    parser.add_argument("--console", action="store_true", help="консольний режим")
    parser.add_argument("--input", default="data/input.txt")
    parser.add_argument("--output", default="output/output.txt")
    args = parser.parse_args()

    setup_logging("logs/app.log")

    store = Supermarket(
        "Супермаркет",
        product_repo=JsonProductRepository("data/products.json"),
        discount_repo=JsonDiscountRepository("data/discounts.json"),
        receipt_storage=FileReceiptStorage("output/receipts.txt"),
    )
    io = ConsoleIO() if args.console else FileIO(args.input, args.output)

    Simulation(store, io).run()
    if not args.console:
        print(f"Готово. Результат у {args.output}, чеки у output/receipts.txt, лог у logs/app.log")


if __name__ == "__main__":
    main()
