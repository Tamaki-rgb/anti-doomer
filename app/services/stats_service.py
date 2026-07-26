"""Агрегатные счётчики для админ-панели — вынесены из хендлера, чтобы не строить SQL прямо в admin.py."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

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
