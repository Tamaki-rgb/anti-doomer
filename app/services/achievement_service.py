"""
Сервис достижений (Achievement) — бейджи без каталога, без выбора активного.
Пороги и коды описаны декларативно в app/domain/rewards.ACHIEVEMENT_RULES,
здесь только идемпотентная выдача и чтение.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.achievement import Achievement


def get_user_achievements(db: Session, user_id: int) -> list[Achievement]:
    return list(
        db.scalars(
            select(Achievement)
            .where(Achievement.user_id == user_id)
            .order_by(Achievement.earned_at.desc())
        )
    )


def has_achievement(db: Session, user_id: int, code: str) -> bool:
    return db.scalar(
        select(Achievement.id).where(Achievement.user_id == user_id, Achievement.code == code)
    ) is not None


def grant_achievement(db: Session, user_id: int, code: str) -> Achievement | None:
    """Идемпотентно: если уже есть — возвращает None, ничего не создавая."""
    if has_achievement(db, user_id, code):
        return None
    achievement = Achievement(user_id=user_id, code=code)
    db.add(achievement)
    db.flush()
    return achievement
