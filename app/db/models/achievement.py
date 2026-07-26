from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, UniqueConstraint, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Achievement(Base):
    """
    Достижения — это "бейджи" без каталога и без картинки (в отличие от
    Item/UserItem), они не выбираются пользователем и не отображаются
    выборочно — просто накапливаются. Пороги описаны декларативно в
    app/domain/rewards.py (ACHIEVEMENT_RULES), а не здесь и не в balance.py.
    """

    __tablename__ = "achievements"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer(), "sqlite"), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    earned_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (UniqueConstraint("user_id", "code", name="uq_user_achievement"),)

    user = relationship("User", back_populates="achievements")
