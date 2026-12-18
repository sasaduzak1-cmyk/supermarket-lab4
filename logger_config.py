# ===== УЧАСНИК 3 =====
"""Налаштування логування у файл."""
import logging
import os


def setup_logging(log_file="logs/app.log", level=logging.INFO):
    os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        handlers=[logging.FileHandler(log_file, encoding="utf-8")],
        force=True,
    )
