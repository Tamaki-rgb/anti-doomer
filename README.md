# Anti-Doomer

⚠️ **Если у вас уже где-то развёрнута предыдущая версия бота — сначала
прочитайте [`UPGRADING.md`](./UPGRADING.md).** Схема БД и креды подключения
в этом ZIP могут не совпадать с вашей текущей инсталляцией — разворачивание
"вслепую" поверх существующего прода приводило к падению бота (см. историю
в `PROGRESS.md`, раздел "Сессия 3").

Telegram-бот геймификации личной продуктивности через систему квестов и гильдий.

Это — пересобранная архитектура проекта (см. `PROGRESS.md` для полного журнала
решений, найденных багов и плана дальнейших доработок). Краткая карта:

```
app/
├── domain/     — баланс игры, движок эффектов, движок наград (без Telegram/БД)
├── db/         — модели SQLAlchemy, сессии
├── services/   — бизнес-логика (единственное место, где сервисы трогают БД)
└── bot/        — хендлеры Telegram, локали, планировщик, точка входа
alembic/        — миграции БД
tests/          — pytest
media/          — GIF для success/fail/support
```

## Быстрый старт (Docker)

```bash
cp .env.example .env   # заполнить BOT_TOKEN
docker compose up --build
```

Миграции применяются автоматически при старте контейнера бота.

## Локальный запуск без Docker

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # заполнить BOT_TOKEN и DATABASE_URL (нужен Postgres)
alembic upgrade head
python -m app.bot.main
```

## Тесты

```bash
pip install pytest
pytest tests/ -v
```

Тесты используют sqlite in-memory и не требуют Postgres. Полная схема
дополнительно протестирована на реальном Postgres 16 (см. `PROGRESS.md`).

## Добавление новой награды (титул/карточка/достижение)

1. Титул: команда `/add_title код Название Описание` в Telegram, либо строка
   в `TITLE_SEED` (`app/services/rewards_service.py`) для авто-сидирования.
2. Карточка: команда `/add_card код Название` + прикреплённая картинка.
3. Условие выдачи: новая запись в `app/domain/rewards.py`
   (`QUEST_COMPLETION_RULES` / `ACHIEVEMENT_RULES`) — без правки другого кода.

## Добавление питомцев/снаряжения (когда решите делать)

Точки расширения уже готовы, см. `PROGRESS.md` → "Принятые архитектурные
решения":
- `ItemType.PET` / `ItemType.EQUIPMENT` в `app/domain/enums.py`
- `ItemCatalog.effects` (JSON) в `app/db/models/item.py`
- `app/domain/effects.py` — движок применения бонусов к наградам
