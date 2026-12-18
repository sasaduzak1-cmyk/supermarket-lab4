# ===== УЧАСНИК 3 =====
import os
import tempfile
import unittest

from exceptions import DataLoadError, InputExhaustedError
from interfaces import IInputOutput, IReceiptStorage
from io_handlers import FileIO
from simulation import Simulation
from supermarket import Supermarket
from tests.test_order import FakeDiscountRepo, FakeProductRepo


class FakeIO(IInputOutput):
    """Ввід зі списку, вивід у список — без консолі і файлів."""

    def __init__(self, inputs):
        self.inputs = list(inputs)
        self.output = []

    def read(self, prompt=""):
        if not self.inputs:
            raise InputExhaustedError("кінець")
        return self.inputs.pop(0)

    def write(self, text=""):
        self.output.append(text)

    def text(self):
        return "\n".join(self.output)


class MemoryStorage(IReceiptStorage):
    def __init__(self):
        self.saved = []

    def save(self, receipt_text):
        self.saved.append(receipt_text)


def make_sim(inputs):
    storage = MemoryStorage()
    store = Supermarket("Тест", FakeProductRepo(), FakeDiscountRepo(), storage)
    io = FakeIO(inputs)
    return Simulation(store, io), io, storage


class TestSimulation(unittest.TestCase):
    def test_full_purchase(self):
        sim, io, storage = make_sim(["Аня", "500", "3", "1", "2", "5", "TEN", "6", "0"])
        sim.run()
        self.assertAlmostEqual(sim.customer.balance, 320)  # 200 - 10% = 180
        self.assertEqual(len(storage.saved), 1)
        self.assertIn("ФІСКАЛЬНИЙ ЧЕК", io.text())

    def test_wrong_balance_then_ok(self):
        sim, io, _ = make_sim(["Аня", "abc", "-5", "100", "0"])
        sim.run()
        self.assertEqual(sim.customer.balance, 100)
        self.assertIn("Введіть коректне число.", io.text())

    def test_unknown_product(self):
        sim, io, _ = make_sim(["Аня", "100", "3", "42", "1", "0"])
        sim.run()
        self.assertIn("Товар із таким кодом не знайдено.", io.text())

    def test_not_enough_money(self):
        sim, io, storage = make_sim(["Аня", "50", "3", "1", "1", "6", "0"])
        sim.run()
        self.assertIn("Недостатньо коштів", io.text())
        self.assertEqual(storage.saved, [])

    def test_input_ends_without_exit(self):
        sim, io, _ = make_sim(["Аня", "100"])
        sim.run()
        self.assertIn("Вхідні команди закінчилися. Завершення.", io.text())

    def test_invalid_menu(self):
        sim, io, _ = make_sim(["Аня", "100", "9", "0"])
        sim.run()
        self.assertIn("Невірний пункт меню.", io.text())


class TestFileIO(unittest.TestCase):
    def test_read_write(self):
        with tempfile.TemporaryDirectory() as d:
            inp, out = os.path.join(d, "in.txt"), os.path.join(d, "out.txt")
            with open(inp, "w", encoding="utf-8") as f:
                f.write("привіт\n")
            io = FileIO(inp, out)
            self.assertEqual(io.read("> "), "привіт")
            io.write("тест")
            with self.assertRaises(InputExhaustedError):
                io.read()
            with open(out, encoding="utf-8") as f:
                self.assertEqual(f.read(), "> привіт\nтест\n")

    def test_missing_input(self):
        with self.assertRaises(DataLoadError):
            FileIO("nope.txt", "out.txt")


if __name__ == "__main__":
    unittest.main()
