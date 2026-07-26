from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, UniqueConstraint, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class QuestVote(Base):
    __tablename__ = "quest_votes"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer(), "sqlite"), primary_key=True, autoincrement=True)
    quest_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("quests.id"), nullable=False)
    voter_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    vote: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (UniqueConstraint("quest_id", "voter_id", name="uq_quest_vote"),)

    quest = relationship("Quest", back_populates="votes")
    voter = relationship("User", back_populates="votes")
