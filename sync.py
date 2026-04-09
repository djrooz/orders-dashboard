"""
sync.py — RetailCRM → Supabase (через REST API, без библиотеки supabase)
Установка: pip install requests
Запуск:    python sync.py
"""

import json
import requests

RETAILCRM_URL     = "https://rooztum.retailcrm.ru"
RETAILCRM_API_KEY = "JhjJmouschnTo9tVITi67G1iswUNYLXH"

SUPABASE_URL      = "https://svgahpmthexadgpqtlgn.supabase.co"
SUPABASE_KEY      = "sb_secret_nljcws8PvYojwANDR5hbhw_v31dhZrp"

SUPABASE_HEADERS  = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type":  "application/json",
    "Prefer":        "resolution=merge-duplicates",
}


def fetch_all_orders() -> list:
    all_orders, page = [], 1
    while True:
        resp = requests.get(
            f"{RETAILCRM_URL}/api/v5/orders",
            params={"apiKey": RETAILCRM_API_KEY, "limit": 100, "page": page},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        orders = data.get("orders", [])
        all_orders.extend(orders)
        pagination = data.get("pagination", {})
        print(f"  Страница {page}/{pagination.get('totalPageCount', 1)} — {len(orders)} заказов")
        if page >= pagination.get("totalPageCount", 1):
            break
        page += 1
    return all_orders


def adapt(order: dict) -> dict:
    customer = order.get("customer", {})
    phones = customer.get("phones", [])
    phone = phones[0].get("number", "") if phones else ""
    name = f"{customer.get('firstName', '')} {customer.get('lastName', '')}".strip()
    if not name:
        name = f"{order.get('firstName', '')} {order.get('lastName', '')}".strip()

    return {
        "crm_id":        str(order["id"]),
        "external_id":   order.get("externalId", ""),
        "number":        order.get("number", ""),
        "status":        order.get("status", ""),
        "total":         float(order.get("summ") or order.get("totalSumm") or 0),
        "created_at":    order.get("createdAt"),
        "customer_name": name or "—",
        "customer_phone": phone,
        "items_count":   len(order.get("items", [])),
    }


def upsert_orders(rows: list) -> int:
    resp = requests.post(
        f"{SUPABASE_URL}/rest/v1/orders",
        headers=SUPABASE_HEADERS,
        json=rows,
        timeout=30,
    )
    if not resp.ok:
        print(f"  Ошибка Supabase: {resp.status_code} — {resp.text[:300]}")
        resp.raise_for_status()
    return len(rows)


def main():
    print("Получаем заказы из RetailCRM...")
    crm_orders = fetch_all_orders()
    print(f"Всего: {len(crm_orders)}\n")

    rows = [adapt(o) for o in crm_orders]

    print("Сохраняем в Supabase...")
    saved = upsert_orders(rows)
    print(f"Готово: {saved} записей сохранено.")


if __name__ == "__main__":
    main()
