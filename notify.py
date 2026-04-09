"""
notify.py — уведомление в Telegram при заказах > 50 000 ₸
Установка: pip install requests
Запуск:    python notify.py
"""

import requests

SUPABASE_URL = "https://svgahpmthexadgpqtlgn.supabase.co"
SUPABASE_KEY = "sb_publishable_ay_UtGy7aQFJPDjh8R_b6A_rCR4T8ZN"

TG_TOKEN  = "8659254468:AAEPx8eXeXx0GcaxSWSsweJbhrXTOjvbfDw"
TG_CHAT_ID = "850982634"
HIGH_AMOUNT = 50_000


def get_big_orders() -> list:
    resp = requests.get(
        f"{SUPABASE_URL}/rest/v1/orders",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
        },
        params={
            "select": "*",
            "total": f"gt.{HIGH_AMOUNT}",
            "order": "created_at.desc",
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def send_telegram(text: str):
    requests.post(
        f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
        json={
            "chat_id":    TG_CHAT_ID,
            "text":       text,
            "parse_mode": "Markdown",
        },
        timeout=10,
    )


def main():
    print("Получаем крупные заказы из Supabase...")
    orders = get_big_orders()
    print(f"Найдено: {len(orders)} заказов > {HIGH_AMOUNT:,} ₸\n")

    for o in orders:
        total = float(o.get("total", 0))
        text = (
            f"🔥 *Крупный заказ!*\n"
            f"№ {o.get('number') or o.get('crm_id')}\n"
            f"💰 Сумма: *{total:,.0f} ₸*\n"
            f"👤 Клиент: {o.get('customer_name', '—')}\n"
            f"📱 Телефон: {o.get('customer_phone', '—')}\n"
            f"📋 Статус: `{o.get('status', '—')}`"
        )
        send_telegram(text)
        print(f"  ✓ Отправлено: {o.get('customer_name')} | {total:,.0f} ₸")

    print(f"\nГотово: {len(orders)} уведомлений отправлено.")


if __name__ == "__main__":
    main()
