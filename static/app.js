// ===== ЛР4: УЧАСНИК 1 (+ вставка УЧАСНИКА 3) =====
// Клієнт: відправляє запити на сервер (fetch) і показує відповідь на сторінці.

// ---------- запит до сервера ----------
async function api(method, url, body) {
    const options = { method, headers: { "Content-Type": "application/json" } };
    if (body !== undefined) options.body = JSON.stringify(body);

    let response;
    try {
        response = await fetch(url, options);
    } catch (e) {
        throw new Error("Немає зв'язку з сервером.");
    }
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Помилка запиту");
    return data;
}

// ---------- допоміжні ----------
function showMessage(text, isError = false) {
    const box = document.getElementById("message");
    box.textContent = text;
    box.className = "message" + (isError ? " error" : "");
    clearTimeout(showMessage.timer);
    showMessage.timer = setTimeout(() => box.classList.add("hidden"), 4000);
}

function money(value) {
    return Number(value).toFixed(2) + " грн";
}

// ---------- каталог ----------
async function loadProducts() {
    const data = await api("GET", "/api/products");
    const body = document.getElementById("products-body");
    body.innerHTML = "";
    for (const p of data.products) {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${p.code}</td>
            <td title="${p.description}">${p.name}</td>
            <td>${p.category}</td>
            <td>${money(p.price)}</td>
            <td>${p.quantity} шт.</td>
            <td><input type="number" min="1" value="1" id="qty-${p.code}"></td>
            <td><button>Додати</button></td>`;
        tr.querySelector("button").addEventListener("click", () => addToCart(p.code));
        body.appendChild(tr);
    }
}

async function loadDiscounts() {
    const data = await api("GET", "/api/discounts");
    const list = document.getElementById("discounts-list");
    list.innerHTML = "";
    for (const d of data.discounts) {
        const li = document.createElement("li");
        li.textContent = `${d.code} — ${d.percent}% (від ${d.min_total} грн). ${d.description}`;
        if (!d.active) li.className = "inactive";
        list.appendChild(li);
    }
}

// ---------- покупець ----------
async function loadBalance() {
    const data = await api("GET", "/api/balance");
    if (!data.registered) return false;
    document.getElementById("user-info").textContent = `${data.name} | Баланс: ${money(data.balance)}`;
    document.getElementById("register-section").classList.add("hidden");
    document.getElementById("shop").classList.remove("hidden");
    return true;
}

async function register(event) {
    event.preventDefault();
    try {
        const data = await api("POST", "/api/register", {
            name: document.getElementById("reg-name").value,
            balance: document.getElementById("reg-balance").value,
        });
        showMessage(data.message);
        await loadBalance();
        await loadOrder();
    } catch (e) {
        showMessage(e.message, true);
    }
}

// ---------- замовлення ----------
async function addToCart(code) {
    const quantity = document.getElementById(`qty-${code}`).value;
    try {
        const data = await api("POST", "/api/cart", { code, quantity });
        showMessage(data.message);
        renderOrder(data.order);
    } catch (e) {
        showMessage(e.message, true);
    }
}

async function loadOrder() {
    renderOrder(await api("GET", "/api/order"));
}

function renderOrder(order) {
    const list = document.getElementById("order-items");
    list.innerHTML = "";
    if (order.items.length === 0) {
        list.innerHTML = "<li>Кошик порожній.</li>";
    }
    for (const item of order.items) {
        const li = document.createElement("li");
        li.textContent = `${item.name} x${item.quantity} = ${money(item.sum)}`;
        list.appendChild(li);
    }
    let totals = `Сума без знижки: ${money(order.subtotal)}`;
    if (order.discount) {
        totals += `<br>Промокод ${order.discount.code} (-${order.discount.percent}%): -${money(order.subtotal - order.total)}`;
    }
    totals += `<br><b>До сплати: ${money(order.total)}</b>`;
    document.getElementById("order-totals").innerHTML = totals;
}

// ===== УЧАСНИК 3: ВСТАВИТИ КОД ТУТ (функції applyPromo і checkout) =====

// ===== КІНЕЦЬ ВСТАВКИ УЧАСНИКА 3 =====

// ---------- старт ----------
document.getElementById("register-form").addEventListener("submit", register);
document.getElementById("promo-btn").addEventListener("click", () => applyPromo());
document.getElementById("checkout-btn").addEventListener("click", () => checkout());

(async function init() {
    try {
        await Promise.all([loadProducts(), loadDiscounts()]);
        if (await loadBalance()) await loadOrder();
    } catch (e) {
        showMessage(e.message, true);
    }
})();
