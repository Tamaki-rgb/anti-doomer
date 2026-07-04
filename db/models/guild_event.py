from datetime import datetime
from sqlalchemy import BigInteger, String, DateTime, ForeignKey, func, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class GuildEvent(Base):
    __tablename__ = "guild_events"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    guild_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("guilds.id"), nullable=False)
    user_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True)
    quest_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("quests.id"), nullable=True)
    # new_member / new_quest / quest_completed / quest_failed /
    # role_changed / team_quest / quest_pending_review
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    guild = relationship("Guild", back_populates="events")
    user = relationship("User", back_populates="events")
    quest = relationship("Quest", back_populates="events")
    reactions = relationship("Reaction", back_populates="event")
