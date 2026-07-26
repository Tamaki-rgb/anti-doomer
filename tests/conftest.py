import os

os.environ.setdefault("BOT_TOKEN", "test-token")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

import pytest

from app.db.base import Base
from app.db import models  # noqa: F401 — регистрирует все модели в Base.metadata
from app.db.session import SessionLocal, engine


@pytest.fixture()
def db():
    """Чистая схема на каждый тест — создаём таблицы, отдаём сессию, дропаем таблицы."""
    Base.metadata.create_all(engine)
    session = SessionLocal()
    try:
        yield session
        session.rollback()
    finally:
        session.close()
        Base.metadata.drop_all(engine)
