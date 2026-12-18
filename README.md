# Лабораторна робота №4 — Супермаркет (веб-клієнт + сервер)

Розширення ЛР3: веб-сторінка (HTML + JavaScript) відправляє запити на сервер (Python),
сервер обробляє їх логікою супермаркету і повертає результат у форматі JSON.

## Запуск
Потрібен Python 3.8+ (https://www.python.org/downloads/), сторонні бібліотеки не потрібні.

1. Завантаж репозиторій (Code → Download ZIP) і розпакуй.
2. Двічі натисни `START.bat` — сервер запуститься, браузер відкриється сам.
3. Якщо браузер не відкрився — перейди на http://127.0.0.1:8000
4. Зупинити сервер: Ctrl+C у вікні або просто закрити його.

Або вручну: `python server.py`

Тести: `python -m unittest discover -v`
Лог сервера: `logs/server.log`, чеки: `output/receipts.txt`.

## Як це працює
```
Браузер (static/app.js)  --fetch JSON-->  server.py  -->  web_service.py  -->  Supermarket / Order
                         <--JSON-------   (200 / 400 / 404 / 500)
```

| Метод | Шлях | Що робить |
|---|---|---|
| GET | `/api/products` | список товарів |
| GET | `/api/discounts` | список промокодів |
| GET | `/api/balance` | дані покупця |
| GET | `/api/order` | поточне замовлення |
| POST | `/api/register` | `{name, balance}` — реєстрація |
| POST | `/api/cart` | `{code, quantity}` — додати товар |
| POST | `/api/promo` | `{code}` — застосувати промокод |
| POST | `/api/checkout` | оплата, повертає чек |

Помилки (немає товару, мало грошей, невірний промокод) сервер повертає з кодом 400 і
`{"error": "..."}`, а сторінка показує їх червоним повідомленням.

## Розподіл роботи
| Учасник | Що зроблено |
|---|---|
| 1 | `server.py` (HTTP-сервер, маршрути, DI), `web_service.py` (товари, реєстрація, кошик), `static/index.html`, `static/style.css`, `static/app.js` (запити, каталог, кошик), `tests/test_web_service.py` |
| 2 | `web_service.py` — серверна обробка промокоду та оплати (`apply_promo`, `checkout`) |
| 3 | `static/app.js` — клієнтські функції промокоду та оплати (`applyPromo`, `checkout`) |
