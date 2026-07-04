from datetime import datetime
from sqlalchemy.orm import Session
from db.models.quest import Quest
from db.models.quest_vote import QuestVote
from bot.locales.ru import DIFFICULTY_POINTS, DIFFICULTY_XP


def create_quest(db: Session, user_id: int, guild_id: int, title: str,
                 difficulty: str, deadline: datetime,
                 description: str | None = None) -> Quest:
    quest = Quest(
        user_id=user_id, guild_id=guild_id, title=title,
        description=description, difficulty=difficulty,
        reward_points=DIFFICULTY_POINTS[difficulty],
        xp_reward=DIFFICULTY_XP[difficulty],
        deadline=deadline, status="active",
    )
    db.add(quest)
    db.commit()
    db.refresh(quest)
    return quest


def get_active_quests(db: Session, user_id: int) -> list[Quest]:
    return (
        db.query(Quest)
        .filter(Quest.user_id == user_id, Quest.status.in_(["active", "pending_review"]))
        .order_by(Quest.deadline.asc())
        .all()
    )


def get_quest_by_id(db: Session, quest_id: int) -> Quest | None:
    return db.query(Quest).filter(Quest.id == quest_id).first()


def submit_for_review(db: Session, quest: Quest, proof_type: str,
                      proof_content: str) -> Quest:
    quest.status = "pending_review"
    quest.proof_type = proof_type
    quest.proof_content = proof_content
    db.commit()
    db.refresh(quest)
    return quest


def complete_quest(db: Session, quest: Quest) -> Quest:
    quest.status = "completed"
    db.commit()
    db.refresh(quest)
    return quest


def fail_quest(db: Session, quest: Quest) -> Quest:
    quest.status = "failed"
    db.commit()
    db.refresh(quest)
    return quest


def reject_quest(db: Session, quest: Quest) -> Quest:
    quest.status = "failed"
    db.commit()
    db.refresh(quest)
    return quest


def mark_notified(db: Session, quest: Quest) -> Quest:
    quest.notified = 1
    db.commit()
    db.refresh(quest)
    return quest


def set_vote_message_id(db: Session, quest: Quest, message_id: int) -> Quest:
    quest.vote_message_id = message_id
    db.commit()
    db.refresh(quest)
    return quest


def get_overdue_unnotified(db: Session) -> list[Quest]:
    now = datetime.now()
    return (
        db.query(Quest)
        .filter(Quest.status == "active", Quest.notified == 0, Quest.deadline <= now)
        .all()
    )


def add_vote(db: Session, quest_id: int, voter_id: int, vote: bool) -> QuestVote | None:
    existing = db.query(QuestVote).filter(
        QuestVote.quest_id == quest_id,
        QuestVote.voter_id == voter_id
    ).first()
    if existing:
        return None
    qv = QuestVote(quest_id=quest_id, voter_id=voter_id, vote=vote)
    db.add(qv)
    db.commit()
    db.refresh(qv)
    return qv


def count_votes(db: Session, quest_id: int) -> tuple[int, int]:
    """Возвращает (подтверждений, отклонений)."""
    votes = db.query(QuestVote).filter(QuestVote.quest_id == quest_id).all()
    yes = sum(1 for v in votes if v.vote)
    no  = sum(1 for v in votes if not v.vote)
    return yes, no


def get_weekly_completed(db: Session, guild_id: int) -> list[Quest]:
    from datetime import timedelta
    week_ago = datetime.now() - timedelta(days=7)
    return (
        db.query(Quest)
        .filter(Quest.guild_id == guild_id, Quest.status == "completed",
                Quest.created_at >= week_ago)
        .all()
    )
