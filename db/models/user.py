from datetime import datetime, date
from sqlalchemy import BigInteger, String, Integer, DateTime, Date, ForeignKey, func, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    telegram_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    guild_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("guilds.id"), nullable=True)
    active_guild_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("guilds.id"), nullable=True)
    hero_name: Mapped[str] = mapped_column(String(100), nullable=False)
    motivation: Mapped[str] = mapped_column(String(500), nullable=False)
    main_goal: Mapped[str] = mapped_column(String(500), nullable=False)
    reputation: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    quests_done: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    quests_failed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    xp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    level: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    current_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    best_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_completed_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    language_code: Mapped[str] = mapped_column(String(5), default="ru", nullable=False)
    onboarding_done: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # Личный Premium теперь не бессрочный, а на срок (по умолчанию 3 месяца).
    # None + is_premium=True трактуется как "бессрочный" — так помечены
    # премиумы, выданные ДО этого патча (обратная совместимость),
    # чтобы у существующих пользователей никто ничего не отобрал.
    premium_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Чтобы не дублировать напоминание "премиум скоро закончится" каждый день.
    premium_expiry_notified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # V3 Patch2 — косметика личного Premium
    custom_emoji: Mapped[str | None] = mapped_column(String(10), nullable=True)
    personal_note: Mapped[str | None] = mapped_column(String(60), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    guild = relationship("Guild", back_populates="users", foreign_keys=[guild_id])
    active_guild = relationship("Guild", foreign_keys=[active_guild_id])
    quests = relationship("Quest", back_populates="user")
    events = relationship("GuildEvent", back_populates="user")
    memberships = relationship("Membership", back_populates="user")
    votes = relationship("QuestVote", back_populates="voter")
    reactions = relationship("Reaction", back_populates="user")
    checkins = relationship("DailyCheckin", back_populates="user")
    achievements = relationship("Achievement", back_populates="user")
    owned_titles = relationship("UserTitle", back_populates="user")
    owned_cards  = relationship("UserCard", back_populates="user")
