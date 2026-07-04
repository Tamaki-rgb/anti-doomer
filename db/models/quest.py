from datetime import datetime
from sqlalchemy import BigInteger, String, Integer, DateTime, ForeignKey, func, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class Quest(Base):
    __tablename__ = "quests"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    guild_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("guilds.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False)
    reward_points: Mapped[int] = mapped_column(Integer, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    deadline: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    # active / pending_review / completed / failed
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    # solo / team
    quest_type: Mapped[str] = mapped_column(String(10), default="solo", nullable=False)
    proof_type: Mapped[str | None] = mapped_column(String(20), nullable=True)
    proof_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    notified: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # сообщение в группе с голосованием
    vote_message_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="quests")
    events = relationship("GuildEvent", back_populates="quest")
    votes = relationship("QuestVote", back_populates="quest")
    members = relationship("QuestMember", back_populates="quest")
