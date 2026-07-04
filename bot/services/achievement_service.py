import logging
from sqlalchemy.orm import Session
from db.models.achievement import Achievement
from db.models.user import User

logger = logging.getLogger(__name__)


def has_achievement(db: Session, user_id: int, code: str) -> bool:
    return db.query(Achievement).filter(
        Achievement.user_id == user_id,
        Achievement.code == code,
    ).first() is not None


def grant_achievement(db: Session, user_id: int, code: str) -> Achievement | None:
    if has_achievement(db, user_id, code):
        return None
    a = Achievement(user_id=user_id, code=code)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


def get_user_achievements(db: Session, user_id: int) -> list[Achievement]:
    return db.query(Achievement).filter(Achievement.user_id == user_id).all()


def check_and_grant(db: Session, user: User) -> list[str]:
    """
    Проверяет все условия достижений для пользователя.
    Возвращает список кодов новых разблокированных достижений.
    """
    new_achievements = []

    checks = [
        ("first_quest",    user.quests_done >= 1),
        ("quests_5",       user.quests_done >= 5),
        ("quests_10",      user.quests_done >= 10),
        ("quests_25",      user.quests_done >= 25),
        ("streak_3",       user.best_streak >= 3),
        ("streak_7",       user.best_streak >= 7),
        ("streak_30",      user.best_streak >= 30),
        ("reputation_100", user.reputation >= 100),
    ]

    for code, condition in checks:
        if condition:
            result = grant_achievement(db, user.id, code)
            if result:
                new_achievements.append(code)

    return new_achievements


def check_hard_quest_achievements(db: Session, user: User) -> list[str]:
    """Проверяет достижения связанные со сложными квестами."""
    from db.models.quest import Quest
    hard_count = db.query(Quest).filter(
        Quest.user_id == user.id,
        Quest.difficulty == "hard",
        Quest.status == "completed",
    ).count()

    new_achievements = []
    if hard_count >= 1:
        r = grant_achievement(db, user.id, "hard_quest")
        if r:
            new_achievements.append("hard_quest")
    if hard_count >= 5:
        r = grant_achievement(db, user.id, "hard_quests_5")
        if r:
            new_achievements.append("hard_quests_5")
    return new_achievements
