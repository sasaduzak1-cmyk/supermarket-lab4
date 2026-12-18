# ===== ЛР4: УЧАСНИК 1 =====
"""HTTP-сервер: віддає веб-сторінку (static/) і обробляє запити /api/*.

Запуск:  python server.py      ->  відкрити http://127.0.0.1:8000
"""
import json
import logging
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from exceptions import ShopError
from logger_config import setup_logging
from repository import FileReceiptStorage, JsonDiscountRepository, JsonProductRepository
from supermarket import Supermarket
from web_service import WebShopService

logger = logging.getLogger("server")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

# (метод, шлях) -> функція(service, data)
ROUTES = {
    ("GET", "/api/products"): lambda s, d: s.get_products(),
    ("GET", "/api/discounts"): lambda s, d: s.get_discounts(),
    ("GET", "/api/balance"): lambda s, d: s.get_balance(),
    ("GET", "/api/order"): lambda s, d: s.get_order(),
    ("POST", "/api/register"): lambda s, d: s.register(d),
    ("POST", "/api/cart"): lambda s, d: s.add_to_cart(d),
    ("POST", "/api/promo"): lambda s, d: s.apply_promo(d),
    ("POST", "/api/checkout"): lambda s, d: s.checkout(),
}


def make_handler(service: WebShopService):
    """Створює клас обробника з уже переданим сервісом (Dependency Injection)."""

    class ShopHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=STATIC_DIR, **kwargs)

        # ---------- маршрутизація ----------
        def do_GET(self):
            if self.path.startswith("/api/"):
                self._handle_api("GET")
            else:
                super().do_GET()  # index.html, app.js, style.css

        def do_POST(self):
            self._handle_api("POST")

        # ---------- обробка API ----------
        def _handle_api(self, method):
            path = self.path.split("?")[0]
            route = ROUTES.get((method, path))
            if route is None:
                return self._send_json(404, {"error": f"Невідомий запит: {method} {path}"})
            try:
                data = self._read_json() if method == "POST" else {}
                result = route(service, data)
                logger.info("%s %s -> 200", method, path)
                self._send_json(200, result)
            except (ShopError, ValueError) as e:
                logger.warning("%s %s -> 400: %s", method, path, e)
                self._send_json(400, {"error": str(e)})
            except Exception:
                logger.exception("%s %s -> 500", method, path)
                self._send_json(500, {"error": "Внутрішня помилка сервера."})

        def _read_json(self):
            length = int(self.headers.get("Content-Length", 0))
            if length == 0:
                return {}
            try:
                return json.loads(self.rfile.read(length).decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                raise ValueError("Некоректний JSON у запиті.")

        def _send_json(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):  # стандартний лог -> у наш файл
            logger.debug(fmt, *args)

    return ShopHandler


def create_service():
    store = Supermarket(
        "Супермаркет",
        product_repo=JsonProductRepository(os.path.join(BASE_DIR, "data", "products.json")),
        discount_repo=JsonDiscountRepository(os.path.join(BASE_DIR, "data", "discounts.json")),
        receipt_storage=FileReceiptStorage(os.path.join(BASE_DIR, "output", "receipts.txt")),
    )
    return WebShopService(store)


def main(host="127.0.0.1", port=8000):
    setup_logging(os.path.join(BASE_DIR, "logs", "server.log"))
    server = ThreadingHTTPServer((host, port), make_handler(create_service()))
    logger.info("Сервер запущено на http://%s:%d", host, port)
    print(f"Сервер працює: http://{host}:{port}  (Ctrl+C — зупинити)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер зупинено.")
    finally:
        server.server_close()
        logger.info("Сервер зупинено")


if __name__ == "__main__":
    main()
