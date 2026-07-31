"""
Конфигурация приложения. Читается один раз при импорте.

Оригинал использовал `os.environ["BOT_TOKEN"]` напрямую — при отсутствии
переменной падал с малопонятным `KeyError: 'BOT_TOKEN'`. Здесь та же простота
(без лишней зависимости от pydantic-settings), но с понятным сообщением.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def _required(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Обязательная переменная окружения '{name}' не задана. "
            f"Проверь файл .env или переменные окружения контейнера."
        )
    return value


BOT_TOKEN: str = _required("BOT_TOKEN")
DATABASE_URL: str = _required("DATABASE_URL")

# ADMIN_USER_ID поддерживает несколько ID через запятую, например:
# ADMIN_USER_ID=1881831002,6698381541
# Это сделано так, а не через отдельную переменную ADMIN_USER_IDS, чтобы не
# плодить вторую точку конфигурации — обратная совместимость полная: одно
# значение без запятой работает ровно как раньше.
_admin_ids_raw = os.environ.get("ADMIN_USER_ID", "1881831002")
ADMIN_USER_IDS: list[int] = [int(x.strip()) for x in _admin_ids_raw.split(",") if x.strip()]
# Первый ID из списка — оставлен под именем ADMIN_USER_ID для обратной
# совместимости (используется в tests/test_admin_handler.py и как "основной"
# админ для дефолтов). Проверка прав доступа должна идти через ADMIN_USER_IDS
# (см. app/bot/handlers/admin.py::is_admin), а не через это значение.
ADMIN_USER_ID: int = ADMIN_USER_IDS[0]

# Таймзона для cron-задач планировщика (напоминания, отчёты и т.д.).
# Задаётся явно, не зависит от таймзоны ОС контейнера (см. PROGRESS.md —
# в оригинале это уже было пофикшено патчем, сохраняем поведение).
TIMEZONE: str = os.environ.get("TIMEZONE", "Asia/Almaty")

# Управляет только логированием SQL-запросов, полезно на этапе отладки миграции.
SQL_ECHO: bool = os.environ.get("SQL_ECHO", "false").lower() == "true"
