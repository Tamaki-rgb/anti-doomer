"""
Сервис гильдии.

Как и в user_service: без db.commit() внутри (коммитит session_scope),
пороги/окна времени берутся из app/domain/balance вместо хардкода на месте.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.guild import Guild
from app.db.models.guild_event import GuildEvent
from app.db.models.membership import Membership
from app.db.models.quest import Quest
from app.db.models.user import User
from app.domain import balance
from app.domain.enums import QuestStatus


def get_guild_by_chat_id(db: Session, telegram_chat_id: int) -> Guild | None:
    return db.scalar(select(Guild).where(Guild.telegram_chat_id == telegram_chat_id))


def get_guild_by_id(db: Session, guild_id: int) -> Guild | None:
    return db.get(Guild, guild_id)


def get_all_guilds(db: Session) -> list[Guild]:
    return list(db.scalars(select(Guild).order_by(Guild.created_at.desc())))


def get_guilds_for_user(db: Session, user_id: int) -> list[Guild]:
    return list(
        db.scalars(
            select(Guild)
            .join(Membership, Membership.guild_id == Guild.id)
            .where(Membership.user_id == user_id)
            .order_by(Guild.title.asc(), Guild.created_at.desc())
        )
    )


def create_guild(db: Session, telegram_chat_id: int, title: str, owner_id: int | None = None) -> Guild:
    guild = Guild(telegram_chat_id=telegram_chat_id, title=title, owner_id=owner_id)
    db.add(guild)
    db.flush()
    return guild


def log_event(
    db: Session, guild_id: int, event_type: str,
    user_id: int | None = None, quest_id: int | None = None, payload: str | None = None,
) -> GuildEvent:
    event = GuildEvent(
        guild_id=guild_id, user_id=user_id, quest_id=quest_id,
        event_type=str(event_type), payload=payload,
    )
    db.add(event)
    db.flush()
    return event


def get_guild_history(db: Session, guild_id: int, limit: int = 20) -> list[GuildEvent]:
    return list(
        db.scalars(
            select(GuildEvent)
            .where(GuildEvent.guild_id == guild_id)
            .order_by(GuildEvent.created_at.desc())
            .limit(limit)
        )
    )


def get_guild_members(db: Session, guild_id: int) -> list[Membership]:
    return list(db.scalars(select(Membership).where(Membership.guild_id == guild_id)))


def get_member_count(db: Session, guild_id: int) -> int:
    return db.scalar(
        select(func.count()).select_from(Membership).where(Membership.guild_id == guild_id)
    ) or 0


def get_active_member_count(db: Session, guild_id: int) -> int:
    """Участники, выполнявшие квест за последние N дней (см. balance.ACTIVE_MEMBER_WINDOW_DAYS)."""
    window_start = date.today() - timedelta(days=balance.ACTIVE_MEMBER_WINDOW_DAYS)
    return db.scalar(
        select(func.count())
        .select_from(Membership)
        .join(User, User.id == Membership.user_id)
        .where(Membership.guild_id == guild_id, User.last_completed_date >= window_start)
    ) or 0


def get_votes_needed(db: Session, guild_id: int, difficulty: str) -> int:
    active = get_active_member_count(db, guild_id)
    return balance.votes_needed(active, difficulty)


def get_guild_stats(db: Session, guild_id: int) -> dict:
    week_ago = datetime.now() - timedelta(days=balance.WEEKLY_STATS_WINDOW_DAYS)
    members = get_guild_members(db, guild_id)

    completed = db.scalar(
        select(func.count()).select_from(Quest).where(
            Quest.guild_id == guild_id,
            Quest.status == QuestStatus.COMPLETED.value,
            Quest.created_at >= week_ago,
        )
    ) or 0
    failed = db.scalar(
        select(func.count()).select_from(Quest).where(
            Quest.guild_id == guild_id,
            Quest.status == QuestStatus.FAILED.value,
            Quest.created_at >= week_ago,
        )
    ) or 0

    inactive_since = date.today() - timedelta(days=balance.INACTIVE_MEMBER_WARNING_DAYS)
    inactive = [
        m for m in members
        if m.user.last_completed_date and m.user.last_completed_date <= inactive_since
    ]
    avg_streak = (
        sum(m.user.current_streak for m in members) / len(members) if members else 0
    )

    return {
        "member_count": len(members),
        "completed_week": completed,
        "failed_week": failed,
        "inactive": inactive,
        "avg_streak": round(avg_streak, 1),
    }


def find_membership_by_hero_name(db: Session, guild_id: int, hero_name: str) -> Membership | None:
    return db.scalar(
        select(Membership)
        .join(User, User.id == Membership.user_id)
        .where(Membership.guild_id == guild_id, User.hero_name == hero_name)
    )


def get_user_role(db: Session, user_id: int, guild_id: int) -> str | None:
    membership = db.scalar(
        select(Membership).where(Membership.user_id == user_id, Membership.guild_id == guild_id)
    )
    return membership.role if membership else None


def extend_premium(db: Session, guild: Guild, days: int = balance.GUILD_PREMIUM_DAYS) -> Guild:
    now = datetime.now()
    if guild.premium_until and guild.premium_until > now:
        guild.premium_until += timedelta(days=days)
    else:
        guild.premium_until = now + timedelta(days=days)
    guild.is_premium = True
    return guild


def is_guild_premium_active(guild: Guild) -> bool:
    """Зеркало user_service.is_personal_premium_active — та же логика "бессрочный, если premium_until is None"."""
    if not guild.is_premium:
        return False
    if guild.premium_until is None:
        return True
    return guild.premium_until > datetime.now()


def get_guilds_with_premium_expiring_in(db: Session, days_before: int) -> list[Guild]:
    """Зеркало user_service.get_users_with_premium_expiring_in — см. там за обоснованием дата-based подхода."""
    now = datetime.now()
    target_date = (now + timedelta(days=days_before)).date()
    start = datetime.combine(target_date, datetime.min.time())
    end = start + timedelta(days=1)
    return list(
        db.scalars(
            select(Guild).where(
                Guild.is_premium.is_(True),
                Guild.premium_until >= start,
                Guild.premium_until < end,
            )
        )
    )


def get_expired_guilds(db: Session) -> list[Guild]:
    now = datetime.now()
    return list(
        db.scalars(
            select(Guild).where(
                Guild.is_premium.is_(True),
                Guild.premium_until.isnot(None),
                Guild.premium_until <= now,
            )
        )
    )


def revoke_guild_premium(db: Session, guild: Guild) -> Guild:
    """
    НАЙДЕННЫЙ БАГ: раньше истечение Guild Premium вообще никак не
    обрабатывалось — is_premium оставался True навсегда. Кастомные GIF-ы
    (GuildMedia) НЕ удаляются здесь и нигде — они остаются в БД и снова
    станут доступны сразу же, как только гильдия купит Premium заново (см.
    app/bot/media.py::send_guild_gif, который теперь проверяет
    is_guild_premium_active() на каждой отправке, а не при загрузке).
    """
    guild.is_premium = False
    guild.premium_until = None
    return guild


def increment_win_streak(db: Session, guild: Guild) -> int:
    guild.win_streak += 1
    return guild.win_streak


def reset_win_streak(db: Session, guild: Guild) -> None:
    guild.win_streak = 0
