# Orders Dashboard — AI Tools Specialist Test

Мини-дашборд заказов: RetailCRM → Supabase → Vercel + Telegram-уведомления.

## Результаты

- 🌐 **Дашборд**: [orders-dashboard-alpha.vercel.app](https://orders-dashboard-alpha.vercel.app)
- 📦 **GitHub**: [github.com/djrooz/orders-dashboard](https://github.com/djrooz/orders-dashboard)
- 📱 **Telegram-бот**: @rooztum_orders_bot — уведомления о заказах > 50 000 ₸

## Стек

- **RetailCRM** — источник заказов (API v5)
- **Supabase** — PostgreSQL база (хранение данных)
- **HTML + Chart.js** — дашборд, задеплоен на Vercel
- **Python + requests** — скрипты загрузки и синхронизации
- **Telegram Bot API** — уведомления о крупных заказах
- **Claude (claude.ai)** — основной AI-инструмент для написания кода

## Структура проекта

```
├── upload_orders.py   # Шаг 2: загрузка mock_orders.json → RetailCRM
├── sync.py            # Шаг 3: RetailCRM → Supabase
├── index.html         # Шаг 4: дашборд (Chart.js)
├── notify.py          # Шаг 5: Telegram-уведомления
├── mock_orders.json   # 50 тестовых заказов
└── README.md
```

## Быстрый старт

```bash
# 1. Установить зависимости
pip install requests

# 2. Загрузить заказы в RetailCRM
python upload_orders.py

# 3. Синхронизировать в Supabase
python sync.py

# 4. Отправить уведомления в Telegram
python notify.py
```

## Промпты для Claude

### Шаг 2 — загрузка заказов
```
Вот структура mock_orders.json. Напиши Python-скрипт который загружает
эти заказы в RetailCRM через API v5 (POST /api/v5/orders/create).
Обработай rate limit, логируй успех/ошибки построчно.
```

### Шаг 3 — синхронизация
```
Напиши sync.py: получить все заказы из RetailCRM API (постраничная загрузка),
адаптировать поля и сохранить в Supabase через REST API без использования
библиотеки supabase (только requests).
```

### Шаг 4 — дашборд
```
Создай один HTML файл с дашбордом заказов из Supabase:
KPI карточки, Bar+Line chart по дням через Chart.js,
таблица последних заказов. Без фреймворков, только vanilla JS.
```

### Шаг 5 — уведомления
```
Напиши notify.py: получить из Supabase заказы с суммой > 50000,
отправить каждый в Telegram через Bot API с форматированием Markdown.
```

## Где застрял и как решил

| Проблема | Решение |
|---|---|
| RetailCRM API 400 на orderType | Запросил список типов через `/api/v5/reference/order-types` — оказалось только `main`, а не `eshop-individual` из mock_orders.json |
| RetailCRM API 400 на items | Добавил обязательное поле `offer.name` внутрь каждого товара — без него API отклоняет запрос |
| supabase библиотека не ставится на Python 3.14 | Написал запросы напрямую через Supabase REST API используя только `requests` |
| Дашборд показывал 0 заказов | Включил RLS политику в Supabase: `create policy "Allow anon read" on orders for select to anon using (true)` |
