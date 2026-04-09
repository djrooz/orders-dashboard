"""
upload_orders.py — загрузка mock_orders.json в RetailCRM
"""

import json
import time
import requests

RETAILCRM_URL = "https://rooztum.retailcrm.ru"
RETAILCRM_API_KEY = "JhjJmouschnTo9tVITi67G1iswUNYLXH"
SITE_CODE = "rooztum"

ORDERS_FILE = "mock_orders.json"


def calc_total(items: list) -> float:
    return sum(item["initialPrice"] * item["quantity"] for item in items)


def upload_order(order: dict, index: int) -> dict:
    """Отправляет один заказ в RetailCRM API v5."""

    # items — RetailCRM требует offer внутри каждого item
    items = []
    for item in order["items"]:
        items.append({
            "productName":  item["productName"],
            "quantity":     item["quantity"],
            "initialPrice": item["initialPrice"],
            "offer": {
                "name": item["productName"],
            }
        })

    crm_order = {
        "externalId":  f"mock-{index}",
        "firstName":   order["firstName"],
        "lastName":    order["lastName"],
        "phone":       order["phone"],
        "email":       order["email"],
        "orderType":   "main",
        "status":      order["status"],
        "summ":        calc_total(order["items"]),
        "items":       items,
        "delivery": {
            "address": {
                "city": order["delivery"]["address"]["city"],
                "text": order["delivery"]["address"]["text"],
            }
        },
    }

    payload = {
        "apiKey": RETAILCRM_API_KEY,
        "site":   SITE_CODE,
        "order":  json.dumps(crm_order, ensure_ascii=False),
    }

    resp = requests.post(
        f"{RETAILCRM_URL}/api/v5/orders/create",
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
    )

    # Показываем тело ошибки если что-то пошло не так
    if not resp.ok:
        print(f"      → HTTP {resp.status_code}: {resp.text[:500]}")
        resp.raise_for_status()

    return resp.json()


def main():
    with open(ORDERS_FILE, encoding="utf-8") as f:
        orders = json.load(f)

    print(f"Загружаем {len(orders)} заказов в {RETAILCRM_URL}...\n")

    ok, fail = 0, 0
    for i, order in enumerate(orders, start=1):
        name = f"{order['firstName']} {order['lastName']}"
        total = calc_total(order["items"])
        try:
            result = upload_order(order, i)
            if result.get("success"):
                crm_id = result.get("id", "?")
                print(f"  [{i:02d}] ✓  {name} | {total:,} ₸ | CRM id: {crm_id}")
                ok += 1
            else:
                err = result.get("errorMsg") or result.get("errors")
                print(f"  [{i:02d}] ✗  {name} | Ошибка: {err}")
                fail += 1
        except Exception as e:
            print(f"  [{i:02d}] ✗  {name} | Исключение: {e}")
            fail += 1

        time.sleep(0.4)

    print(f"\nГотово: {ok} загружено, {fail} ошибок.")


if __name__ == "__main__":
    main()
