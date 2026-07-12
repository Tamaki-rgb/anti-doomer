from sqlalchemy.orm import Session
from db.models.guild import Guild
from db.models.guild_event import GuildEvent
from db.models.membership import Membership
from db.models.quest import Quest
from datetime import datetime, timedelta


def get_guild_by_chat_id(db: Session, telegram_chat_id: int) -> Guild | None:
    return db.query(Guild).filter(Guild.telegram_chat_id == telegram_chat_id).first()

def get_guild_by_id(db: Session, guild_id: int) -> Guild | None:
    return db.query(Guild).filter(Guild.id == guild_id).first()

def get_all_guilds(db: Session) -> list[Guild]:
    return db.query(Guild).order_by(Guild.created_at.desc()).all()


def get_guilds_for_user(db: Session, user_id: int) -> list[Guild]:
    return (
        db.query(Guild)
        .join(Membership, Membership.guild_id == Guild.id)
        .filter(Membership.user_id == user_id)
        .order_by(Guild.title.asc(), Guild.created_at.desc())
        .all()
    )


def create_guild(db: Session, telegram_chat_id: int, title: str,
                 owner_id: int | None = None) -> Guild:
    guild = Guild(telegram_chat_id=telegram_chat_id, title=title, owner_id=owner_id)
    db.add(guild); db.commit(); db.refresh(guild)
    return guild

def log_event(db: Session, guild_id: int, event_type: str,
              user_id: int | None = None, quest_id: int | None = None,
              payload: str | None = None) -> GuildEvent:
    ev = GuildEvent(guild_id=guild_id, user_id=user_id,
                    quest_id=quest_id, event_type=event_type, payload=payload)
    db.add(ev); db.commit(); db.refresh(ev)
    return ev

def get_guild_history(db: Session, guild_id: int, limit: int = 20) -> list[GuildEvent]:
    return (db.query(GuildEvent)
            .filter(GuildEvent.guild_id == guild_id)
            .order_by(GuildEvent.created_at.desc())
            .limit(limit).all())

def get_guild_members(db: Session, guild_id: int) -> list[Membership]:
    return db.query(Membership).filter(Membership.guild_id == guild_id).all()

def get_member_count(db: Session, guild_id: int) -> int:
    return db.query(Membership).filter(Membership.guild_id == guild_id).count()

def get_active_member_count(db: Session, guild_id: int) -> int:
    """Участники активные за последние 30 дней."""
    from db.models.user import User
    from datetime import date
    thirty_ago = date.today() - timedelta(days=30)
    return (db.query(Membership)
            .join(User, User.id == Membership.user_id)
            .filter(Membership.guild_id == guild_id,
                    User.last_completed_date >= thirty_ago)
            .count())

def get_votes_needed(db: Session, guild_id: int, difficulty: str) -> int:
    """
    Система голосования:
    - Меньше 20 активных участников → 2 голоса для любой сложности
    - 20 и больше → easy=3, medium=5, hard=8
    """
    active = get_active_member_count(db, guild_id)
    if active < 20:
        return 2
    return {"easy": 3, "medium": 5, "hard": 8}.get(difficulty, 3)

def get_guild_stats(db: Session, guild_id: int) -> dict:
    week_ago = datetime.now() - timedelta(days=7)
    members  = get_guild_members(db, guild_id)
    completed = db.query(Quest).filter(
        Quest.guild_id == guild_id, Quest.status == "completed",
        Quest.created_at >= week_ago).count()
    failed = db.query(Quest).filter(
        Quest.guild_id == guild_id, Quest.status == "failed",
        Quest.created_at >= week_ago).count()
    from datetime import date
    three_ago = date.today() - timedelta(days=3)
    inactive  = [m for m in members
                 if m.user.last_completed_date and m.user.last_completed_date <= three_ago]
    avg_streak = (sum(m.user.current_streak for m in members) / len(members)
                  if members else 0)
    return {"member_count": len(members), "completed_week": completed,
            "failed_week": failed, "inactive": inactive,
            "avg_streak": round(avg_streak, 1)}

def extend_premium(db: Session, guild: Guild, days: int = 30) -> Guild:
    now = datetime.now()
    if guild.premium_until and guild.premium_until > now:
        guild.premium_until += timedelta(days=days)
    else:
        guild.premium_until = now + timedelta(days=days)
    guild.is_premium = True
    db.commit(); db.refresh(guild)
    return guild

def increment_win_streak(db: Session, guild: Guild) -> int:
    guild.win_streak += 1
    db.commit()
    return guild.win_streak

def reset_win_streak(db: Session, guild: Guild) -> None:
    guild.win_streak = 0
    db.commit()
