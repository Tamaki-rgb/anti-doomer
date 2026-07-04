from datetime import datetime
from sqlalchemy import BigInteger, String, DateTime, ForeignKey, func, JSON, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class Guild(Base):
    __tablename__ = "guilds"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    telegram_chat_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    owner_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True)
    settings: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=dict)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    premium_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Серия побед подряд без провалов
    win_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    users = relationship("User", back_populates="guild", foreign_keys="User.guild_id")
    events = relationship("GuildEvent", back_populates="guild")
    memberships = relationship("Membership", back_populates="guild")
