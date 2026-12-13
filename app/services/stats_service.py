"""Агрегатные счётчики для админ-панели — вынесены из хендлера, чтобы не строить SQL прямо в admin.py."""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.commitment import Commitment
from app.db.models.commitment_log import CommitmentLog
from app.db.models.daily_checkin import DailyCheckin
from app.db.models.guild import Guild
from app.db.models.quest import Quest
from app.db.models.user import User
from app.domain.enums import QuestStatus


def get_health_counts(db: Session) -> dict:
    users = db.scalar(select(func.count()).select_from(User)) or 0
    guilds = db.scalar(select(func.count()).select_from(Guild)) or 0
    premium_users = db.scalar(select(func.count()).select_from(User).where(User.is_premium.is_(True))) or 0
    premium_guilds = db.scalar(select(func.count()).select_from(Guild).where(Guild.is_premium.is_(True))) or 0
    active_quests = db.scalar(select(func.count()).select_from(Quest).where(Quest.status == QuestStatus.ACTIVE.value)) or 0
    pending_deadlines = db.scalar(
        select(func.count()).select_from(Quest).where(
            Quest.status == QuestStatus.ACTIVE.value, Quest.deadline <= datetime.now(),
        )
    ) or 0
    return {
        "users": users, "guilds": guilds, "premium_users": premium_users,
        "premium_guilds": premium_guilds, "active_quests": active_quests,
        "pending_deadlines": pending_deadlines,
    }


def get_bot_stats(db: Session) -> dict:
    users = db.scalar(select(func.count()).select_from(User)) or 0
    guilds = db.scalar(select(func.count()).select_from(Guild)) or 0
    quests = db.scalar(select(func.count()).select_from(Quest)) or 0
    done = db.scalar(select(func.count()).select_from(Quest).where(Quest.status == QuestStatus.COMPLETED.value)) or 0
    failed = db.scalar(select(func.count()).select_from(Quest).where(Quest.status == QuestStatus.FAILED.value)) or 0
    premium = db.scalar(select(func.count()).select_from(User).where(User.is_premium.is_(True))) or 0
    return {"users": users, "guilds": guilds, "quests": quests, "done": done, "failed": failed, "premium": premium}


def _active_user_ids_since(db: Session, since: datetime) -> set[int]:
    """
    "Активность" — любое из трёх реальных действий пользователя: создан
    квест, вручную отвечено на чек-ин обязательства (именно
    answer_yes/answer_no — НЕ автоматический sweep/фриз, см.
    commitment_service.py), дневной чек-ин в гильдии. Джобы-рассылки и
    sweep-события намеренно не считаются активностью — это не действие
    пользователя, а действие бота.
    """
    ids: set[int] = set()
    ids |= set(db.scalars(select(Quest.user_id).where(Quest.created_at >= since)))
    ids |= set(
        db.scalars(
            select(Commitment.user_id)
            .join(CommitmentLog, CommitmentLog.commitment_id == Commitment.id)
            .where(CommitmentLog.answered_at.isnot(None), CommitmentLog.answered_at >= since)
        )
    )
    ids |= set(db.scalars(select(DailyCheckin.user_id).where(DailyCheckin.created_at >= since)))
    return ids


def get_growth_and_retention(db: Session, now: datetime | None = None) -> dict:
    """
    Аналитика роста/удержания для админ-команды /analytics (см. admin.py).

    Retention D7 — упрощённая rolling-метрика, а не строгая посуточная
    когорта: доля пользователей, зарегистрированных 7+ дней назад, у которых
    было хотя бы одно действие за последние 7 дней. Для масштаба проекта
    (десятки/сотни пользователей, не миллионы) это даёт полезный сигнал и
    значительно проще поддерживать, чем настоящую когортную таблицу
    день-в-день — если база вырастет на порядки, можно будет пересмотреть.
    """
    now = now or datetime.now()

    def _since(days: int) -> datetime:
        return now - timedelta(days=days)

    new_24h = db.scalar(select(func.count()).select_from(User).where(User.created_at >= _since(1))) or 0
    new_7d = db.scalar(select(func.count()).select_from(User).where(User.created_at >= _since(7))) or 0
    new_30d = db.scalar(select(func.count()).select_from(User).where(User.created_at >= _since(30))) or 0

    active_24h = len(_active_user_ids_since(db, _since(1)))
    active_7d_ids = _active_user_ids_since(db, _since(7))
    active_30d = len(_active_user_ids_since(db, _since(30)))

    old_user_ids = set(db.scalars(select(User.id).where(User.created_at <= _since(7))))
    retention_d7 = None
    if old_user_ids:
        retained = len(old_user_ids & active_7d_ids)
        retention_d7 = round(retained / len(old_user_ids) * 100)

    active_guild_ids: set[int] = set()
    active_guild_ids |= set(
        db.scalars(select(Quest.guild_id).where(Quest.created_at >= _since(7), Quest.guild_id.isnot(None)))
    )
    active_guild_ids |= set(db.scalars(select(DailyCheckin.guild_id).where(DailyCheckin.created_at >= _since(7))))
    total_guilds = db.scalar(select(func.count()).select_from(Guild)) or 0

    freezes_available_total = db.scalar(select(func.sum(User.streak_freeze_available))) or 0
    users_freeze_used = db.scalar(
        select(func.count()).select_from(User).where(User.streak_freeze_available == 0)
    ) or 0

    return {
        "new_users_24h": new_24h, "new_users_7d": new_7d, "new_users_30d": new_30d,
        "active_users_24h": active_24h, "active_users_7d": len(active_7d_ids), "active_users_30d": active_30d,
        "retention_d7": retention_d7, "old_users_cohort_7d": len(old_user_ids),
        "active_guilds_7d": len(active_guild_ids), "total_guilds": total_guilds,
        "freezes_available_total": freezes_available_total, "users_freeze_used": users_freeze_used,
    }


def _last_activity(db: Session) -> dict[int, datetime]:
    """user_id -> последнее действие (квест, ответ по обязательству, чек-ин)."""
    last: dict[int, datetime] = {}
    queries = (
        select(Quest.user_id, func.max(Quest.created_at)).group_by(Quest.user_id),
        select(Commitment.user_id, func.max(CommitmentLog.answered_at))
        .join(CommitmentLog, CommitmentLog.commitment_id == Commitment.id).group_by(Commitment.user_id),
        select(DailyCheckin.user_id, func.max(DailyCheckin.created_at)).group_by(DailyCheckin.user_id),
    )
    for stmt in queries:
        for user_id, moment in db.execute(stmt):
            if moment and (user_id not in last or moment > last[user_id]):
                last[user_id] = moment
    return last


def get_users_to_nudge(db: Session, now: datetime | None = None) -> list[User]:
    """Молчит 2, 3, 5, 7 дней, дальше раз в неделю (до 60 дней). Не каждый день, чтобы не блокировали."""
    now = now or datetime.now()
    last = _last_activity(db)
    result = []
    for user in db.scalars(select(User)):
        days = (now.date() - last.get(user.id, user.created_at).date()).days
        if days in (2, 3, 5) or (7 <= days <= 60 and days % 7 == 0):
            result.append(user)
    return result


def get_admin_analytics(db: Session, now: datetime | None = None) -> dict:
    now = now or datetime.now()
    users = list(db.scalars(select(User)))
    total = len(users)
    created_quest = set(db.scalars(select(Quest.user_id).distinct()))
    completed = set(db.scalars(select(Quest.user_id).where(Quest.status == QuestStatus.COMPLETED.value)))
    commit = set(db.scalars(select(Commitment.user_id).distinct()))
    last = _last_activity(db)

    def retention(days: int):
        # остался = был активен спустя N+ дней после регистрации
        cohort = [u for u in users if u.created_at <= now - timedelta(days=days)]
        if not cohort:
            return None
        kept = sum(1 for u in cohort if u.id in last and last[u.id] - u.created_at >= timedelta(days=days))
        return round(kept * 100 / len(cohort))

    dau = len(_active_user_ids_since(db, now - timedelta(days=1)))
    mau = len(_active_user_ids_since(db, now - timedelta(days=30)))
    langs: dict[str, int] = {}
    for u in users:
        langs[u.language_code] = langs.get(u.language_code, 0) + 1
    return {
        "total": total, "quest": len(created_quest), "completed": len(completed), "commit": len(commit),
        "never": sum(1 for u in users if u.id not in last),
        "solo": sum(1 for u in users if not u.active_guild_id),
        "d1": retention(1), "d3": retention(3), "d7": retention(7), "d30": retention(30),
        "stickiness": round(dau * 100 / mau) if mau else 0,
        "pending": db.scalar(select(func.count()).select_from(Quest).where(Quest.status == QuestStatus.PENDING_REVIEW.value)) or 0,
        "langs": langs,
    }
