from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.domain.enums import QuestStatus, QuestType


class Quest(Base):
    __tablename__ = "quests"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer(), "sqlite"), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    guild_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("guilds.id"), nullable=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False)

    # Базовая награда на момент создания квеста (см. app/domain/balance.py).
    # Хранится в строке, а не пересчитывается на лету, чтобы изменение баланса
    # не задним числом не меняло награду за уже созданные квесты.
    reward_points: Mapped[int] = mapped_column(Integer, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    deadline: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=QuestStatus.ACTIVE.value, nullable=False)
    quest_type: Mapped[str] = mapped_column(String(10), default=QuestType.SOLO.value, nullable=False)

    proof_type: Mapped[str | None] = mapped_column(String(20), nullable=True)
    proof_content: Mapped[str | None] = mapped_column(Text, nullable=True)

    notified: Mapped[bool] = mapped_column(Integer, default=0, nullable=False)
    vote_message_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="quests")
    events = relationship("GuildEvent", back_populates="quest")
    votes = relationship("QuestVote", back_populates="quest")
    members = relationship("QuestMember", back_populates="quest")
