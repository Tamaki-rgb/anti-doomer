"""
Конфигурация приложения. Читается один раз при импорте.

Оригинал использовал `os.environ["BOT_TOKEN"]` напрямую — при отсутствии
переменной падал с малопонятным `KeyError: 'BOT_TOKEN'`. Здесь та же простота
(без лишней зависимости от pydantic-settings), но с понятным сообщением.
"""
from __future__ import annotations

import os
from datetime import date, datetime
from zoneinfo import ZoneInfo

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

# Ссылка-приглашение в официальную гильдию. Можно переопределить в .env.
OFFICIAL_GUILD_LINK: str = os.environ.get("OFFICIAL_GUILD_LINK") or "https://t.me/+eDS0-5kj3i1jOGIy"

# Управляет только логированием SQL-запросов, полезно на этапе отладки миграции.
SQL_ECHO: bool = os.environ.get("SQL_ECHO", "false").lower() == "true"


def get_app_timezone() -> ZoneInfo:
    """
    НАЙДЕННЫЙ БАГ: TIMEZONE из .env реально применялся только к триггерам
    cron-джоб планировщика (см. scheduler/deadline_checker.py::
    get_scheduler_timezone), а вся бизнес-логика "какой сегодня день" для
    ежедневных обязательств (commitment_service.py, commitments.py,
    deadline_checker.py) считала это через голый `date.today()`/
    `datetime.now()` — то есть по таймзоне ОС контейнера (UTC в Docker,
    см. Dockerfile — там нет ENV TZ), а не по Asia/Almaty из .env.

    Разница в 5 часов (UTC+5) означала, что ровно в полуночном окне по
    Алматы системные часы контейнера ещё показывали ВЧЕРАШНЮЮ дату —
    полуночный sweep обязательств (commitment_midnight_sweep) из-за этого
    видел "сегодня" на 1 день раньше, чем нужно, и пропускал вчерашние
    pending-логи до следующего прогона (сутки задержки), а проверка
    "устарела ли кнопка чек-ина" могла в этом же окне ошибочно считать
    ещё действительную кнопку просроченной.

    Используй today_local() ниже вместо голого date.today() везде, где
    считается "текущий день" для обязательств.
    """
    try:
        return ZoneInfo(TIMEZONE)
    except Exception as e:
        raise RuntimeError(
            f"Некорректная таймзона TIMEZONE={TIMEZONE!r}. Ожидается имя из базы IANA, "
            f"например 'Asia/Almaty' или 'Europe/Moscow'. Исходная ошибка: {e}"
        ) from e


def today_local() -> date:
    """Текущая календарная дата в таймзоне TIMEZONE, а не в таймзоне ОС контейнера."""
    return datetime.now(get_app_timezone()).date()
