# ===== УЧАСНИК 3 =====
"""Реалізації IInputOutput: консоль і файл."""
import logging
import os

from exceptions import DataLoadError, InputExhaustedError
from interfaces import IInputOutput

logger = logging.getLogger(__name__)


class ConsoleIO(IInputOutput):
    def read(self, prompt=""):
        return input(prompt)

    def write(self, text=""):
        print(text)


class FileIO(IInputOutput):
    """Команди читаються з input_file, весь вивід пишеться в output_file."""

    def __init__(self, input_file, output_file):
        try:
            with open(input_file, encoding="utf-8") as f:
                self._lines = [line.rstrip("\n") for line in f]
        except FileNotFoundError:
            logger.error("Вхідний файл не знайдено: %s", input_file)
            raise DataLoadError(f"Вхідний файл не знайдено: {input_file}")
        self._pos = 0
        self.output_file = output_file
        os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
        open(output_file, "w", encoding="utf-8").close()  # очищаємо файл
        logger.info("FileIO: %d рядків із %s", len(self._lines), input_file)

    def read(self, prompt=""):
        if self._pos >= len(self._lines):
            raise InputExhaustedError("Команди у вхідному файлі закінчилися.")
        value = self._lines[self._pos]
        self._pos += 1
        self.write(f"{prompt}{value}")  # дублюємо введене у вихідний файл
        return value

    def write(self, text=""):
        with open(self.output_file, "a", encoding="utf-8") as f:
            f.write(f"{text}\n")
