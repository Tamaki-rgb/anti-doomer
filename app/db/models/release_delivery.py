from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ReleaseDelivery(Base):
    """Кому уже ушло сообщение об обновлении. chat_id=0 — отметка самого релиза."""
    __tablename__ = "release_deliveries"

    release: Mapped[str] = mapped_column(String(20), primary_key=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
