# Контекст проекта

## Цель

TestAntiLood показывает живой срез лимитных заявок бирж по API в браузере. Постоянное хранение рыночных данных пока не включено.

## Текущий стек

- Python 3.12, FastAPI и SQLAlchemy async;
- публичный Spot API Binance как первый адаптер;
- простая HTML-страница без фронтенд-сборки.

## Важные пути

- `app/exchanges/` — адаптеры внешних бирж;
- `app/services/order_book.py` — получение и агрегация живого стакана;
- `app/api/routes.py` — HTTP API;
- `app/models.py` — модель таблицы `market_ticks`;
- `app/templates/` и `app/static/` — браузерный интерфейс.

## Команды

```powershell
docker compose up --build --detach
docker compose logs --tail 100 api
docker compose down
```

После запуска доступны `http://localhost:8000`, `/api/health` и `/api/market-data/latest`.

## Границы

Публичный стакан Binance не требует ключей и не записывается в базу. Для приватных API, торговли, других бирж или постоянного хранения данных необходимо сначала запросить у пользователя конкретный провайдер и способ авторизации.
