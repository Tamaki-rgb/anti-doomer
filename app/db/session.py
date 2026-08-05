"""
Управление сессиями БД.

Отличие от оригинала (`db/session.py`): там `get_session()` просто отдавал
сессию, а вызывающий код делал `try/finally: db.close()` — без `rollback()`.
Если внутри `try` падало исключение ПОСЛЕ одного `db.commit()`, но ДО
следующего (частая ситуация в хендлерах вида "посчитали награду, потом
отправили сообщение в Telegram, потом ещё раз записали в БД"), сессия
оставалась в открытой транзакции с незакоммиченными изменениями, которую
`close()` в лучшем случае просто обрывает. `session_scope()` ниже — это
контекст-менеджер, который либо коммитит всё разом на выходе, либо
откатывает всё при любом исключении, и это единственный способ получить
сессию в сервисном слое.

Сервисы НЕ вызывают `db.commit()` сами (в отличие от оригинала, где почти
каждая функция сервиса делала свой `commit()`) — коммит происходит один раз,
на границе `session_scope()`, вызванной хендлером. Это дополнительно защищает
от ситуации "часть операции в одной бизнес-транзакции сохранилась, часть — нет".
"""
from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import DATABASE_URL, SQL_ECHO

logger = logging.getLogger(__name__)
engine = create_engine(DATABASE_URL, pool_pre_ping=True, echo=SQL_ECHO)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


@contextmanager
def session_scope() -> Iterator[Session]:
    """
    Использование:

        with session_scope() as db:
            user = user_service.get_user_by_telegram_id(db, tg_id)
            quest_service.create_quest(db, ...)
        # тут уже закоммичено; если внутри блока брошено исключение — откачено

    `expire_on_commit=False` в SessionLocal означает, что атрибуты
    ORM-объектов остаются читаемыми и ПОСЛЕ выхода из `with`-блока (не нужно
    городить "сохрани нужные поля в локальные переменные до закрытия сессии",
    как это было в оригинальных хендлерах — см. `handle_vote` в quest.py).
    Писать через эти объекты после выхода из scope всё равно нельзя — для
    новых изменений нужен новый `session_scope()`.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        # Исключение и так пробрасывается дальше (raise) и теперь ловится
        # централизованным app.add_error_handler (см. main.py), но эта
        # запись фиксирует именно момент отката транзакции — полезно для
        # диагностики "упало ли ДО или ПОСЛЕ записи в БД".
        logger.exception("Откат транзакции в session_scope() из-за исключения")
        raise
    finally:
        session.close()
