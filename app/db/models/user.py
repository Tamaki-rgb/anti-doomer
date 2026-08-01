from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer(), "sqlite"), primary_key=True, autoincrement=True)
    telegram_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)

    # Единственный источник правды о текущей гильдии пользователя.
    # В оригинале существовал ещё легаси `guild_id` "для совместимости с V1",
    # который дублировал этот же смысл и требовал синхронизации в двух местах
    # (см. PROGRESS.md, раздел "известные баги оригинала"). Полный список
    # гильдий, в которых состоит пользователь, — через `memberships`.
    active_guild_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("guilds.id"), nullable=True,
    )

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

    # "Стрик-фриз" — один билет, защищающий стрик обязательства от
    # полуночного sweep-сброса (см. commitment_service.apply_streak_freezes).
    # Один на пользователя по умолчанию; пополняется в будущем через
    # Пропуск/Ивенты (сама логика пополнения пока не реализована — только
    # счётчик, чтобы будущим фичам было куда начислять).
    streak_freeze_available: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Рефералка: кто пригласил этого пользователя (deep-link /start
    # ref_<id>, см. app/bot/handlers/registration.py::start). "Подтверждён"
    # ли реферал — НЕ отдельное поле, а вычисляется на лету
    # (referred_by_user_id == X AND quests_done >= 1), см.
    # user_service.count_confirmed_referrals/get_referral_list.
    referred_by_user_id: Mapped[int | None] = mapped_column(
        BigInteger().with_variant(Integer(), "sqlite"), ForeignKey("users.id"), nullable=True,
    )

    language_code: Mapped[str] = mapped_column(String(5), default="ru", nullable=False)
    onboarding_done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # None + is_premium=True => бессрочный Premium (обратная совместимость со
    # старыми выдачами, сделанными до введения срока действия).
    premium_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    premium_expiry_notified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    custom_emoji: Mapped[str | None] = mapped_column(String(10), nullable=True)
    personal_note: Mapped[str | None] = mapped_column(String(60), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    active_guild = relationship("Guild", foreign_keys=[active_guild_id])
    quests = relationship("Quest", back_populates="user")
    events = relationship("GuildEvent", back_populates="user")
    memberships = relationship("Membership", back_populates="user")
    votes = relationship("QuestVote", back_populates="voter")
    reactions = relationship("Reaction", back_populates="user")
    checkins = relationship("DailyCheckin", back_populates="user")
    achievements = relationship("Achievement", back_populates="user")
    # Единый инвентарь: титулы, карточки и (в будущем) питомцы/снаряжение.
    items = relationship("UserItem", back_populates="user")
    commitments = relationship("Commitment", back_populates="user")
