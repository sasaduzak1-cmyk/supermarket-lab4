# ===== ЛР4: УЧАСНИК 1 =====
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from exceptions import ShopError
from server import make_handler
from supermarket import Supermarket
from tests.test_order import FakeDiscountRepo, FakeProductRepo, FakeReceiptStorage
from web_service import WebShopService


def make_service():
    store = Supermarket("Тест", FakeProductRepo(), FakeDiscountRepo(), FakeReceiptStorage())
    return WebShopService(store)


class TestWebShopService(unittest.TestCase):
    def setUp(self):
        self.service = make_service()

    def test_products(self):
        self.assertEqual(self.service.get_products()["products"][0]["name"], "Молоко")

    def test_not_registered(self):
        self.assertFalse(self.service.get_balance()["registered"])
        with self.assertRaises(ShopError):
            self.service.add_to_cart({"code": 1, "quantity": 1})

    def test_register_bad_balance(self):
        with self.assertRaises(ValueError):
            self.service.register({"name": "Аня", "balance": "abc"})

    def test_add_to_cart(self):
        self.service.register({"name": "Аня", "balance": 500})
        result = self.service.add_to_cart({"code": "1", "quantity": "2"})
        self.assertEqual(result["order"]["total"], 200)

    @unittest.skipUnless(hasattr(WebShopService, "checkout"), "ще не вставлено код Учасника 2")
    def test_promo_and_checkout(self):
        self.service.register({"name": "Аня", "balance": 500})
        self.service.add_to_cart({"code": 1, "quantity": 2})
        self.service.apply_promo({"code": "ten"})
        result = self.service.checkout()
        self.assertEqual(result["balance"], 320)
        self.assertIn("ФІСКАЛЬНИЙ ЧЕК", result["receipt"])


class TestHttpServer(unittest.TestCase):
    """Справжні HTTP-запити до сервера, як із браузера."""

    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(make_service()))
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.url + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_get_products(self):
        status, data = self.request("GET", "/api/products")
        self.assertEqual(status, 200)
        self.assertEqual(len(data["products"]), 1)

    def test_register_and_add(self):
        self.assertEqual(self.request("POST", "/api/register", {"name": "Аня", "balance": 300})[0], 200)
        status, data = self.request("POST", "/api/cart", {"code": 1, "quantity": 1})
        self.assertEqual(status, 200)
        self.assertEqual(data["order"]["total"], 100)

    def test_error_returns_400(self):
        status, data = self.request("POST", "/api/register", {"balance": -5})
        self.assertEqual(status, 400)
        self.assertIn("error", data)

    def test_unknown_route_404(self):
        self.assertEqual(self.request("GET", "/api/nope")[0], 404)

    def test_index_page(self):
        with urllib.request.urlopen(self.url + "/") as r:
            self.assertIn("Супермаркет", r.read().decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
