from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session
from db.models.user import User
from db.models.guild import Guild
from db.models.membership import Membership
from bot.locales.ru import XP_PER_LEVEL


def get_user_by_telegram_id(db: Session, telegram_user_id: int) -> User | None:
    return db.query(User).filter(User.telegram_user_id == telegram_user_id).first()


def create_user(db: Session, telegram_user_id: int, hero_name: str,
                motivation: str, main_goal: str) -> User:
    user = User(telegram_user_id=telegram_user_id, hero_name=hero_name,
                motivation=motivation, main_goal=main_goal)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def join_guild(db: Session, user: User, guild: Guild, role: str = "MEMBER") -> Membership:
    # Проверяем нет ли уже членства
    existing = db.query(Membership).filter(
        Membership.user_id == user.id,
        Membership.guild_id == guild.id
    ).first()
    if existing:
        return existing

    membership = Membership(user_id=user.id, guild_id=guild.id, role=role)
    db.add(membership)

    # Совместимость с V1
    if not user.guild_id:
        user.guild_id = guild.id
    user.active_guild_id = guild.id

    db.commit()
    db.refresh(membership)
    return membership


def set_active_guild(db: Session, user: User, guild_id: int) -> User:
    user.active_guild_id = guild_id
    db.commit()
    db.refresh(user)
    return user


def ensure_active_guild(db: Session, user: User) -> bool:
    if user.active_guild_id is not None:
        return True

    memberships = (
        db.query(Membership)
        .filter(Membership.user_id == user.id)
        .order_by(Membership.id.desc())
        .all()
    )
    if not memberships:
        return False

    chosen_guild_id = memberships[0].guild_id
    if len(memberships) > 1:
        chosen_guild_id = memberships[0].guild_id

    user.active_guild_id = chosen_guild_id
    db.commit()
    db.refresh(user)
    return True


def get_user_guilds(db: Session, user: User) -> list:
    return db.query(Membership).filter(Membership.user_id == user.id).all()


def add_reputation_and_xp(db: Session, user: User, points: int, xp: int) -> User:
    user.reputation += points
    user.xp += xp
    user.quests_done += 1

    # Обновляем уровень
    new_level = 1
    for lvl, required_xp in sorted(XP_PER_LEVEL.items(), reverse=True):
        if user.xp >= required_xp:
            new_level = lvl
            break
    user.level = new_level

    db.commit()
    db.refresh(user)
    return user


def increment_failed(db: Session, user: User) -> User:
    user.quests_failed += 1
    db.commit()
    db.refresh(user)
    return user


def update_streak(db: Session, user: User) -> User:
    today = date.today()
    if user.last_completed_date:
        delta = (today - user.last_completed_date).days
        if delta == 1:
            user.current_streak += 1
        elif delta > 1:
            user.current_streak = 1
        # delta == 0 — уже выполнял сегодня, стрик не меняем
    else:
        user.current_streak = 1

    if user.current_streak > user.best_streak:
        user.best_streak = user.current_streak

    user.last_completed_date = today
    db.commit()
    db.refresh(user)
    return user


def get_guild_leaderboard(db: Session, guild_id: int) -> list[User]:
    return (
        db.query(User)
        .join(Membership, Membership.user_id == User.id)
        .filter(Membership.guild_id == guild_id)
        .order_by(User.reputation.desc())
        .all()
    )


def get_membership(db: Session, user_id: int, guild_id: int) -> Membership | None:
    return db.query(Membership).filter(
        Membership.user_id == user_id,
        Membership.guild_id == guild_id
    ).first()


def set_role(db: Session, membership: Membership, role: str) -> Membership:
    membership.role = role
    db.commit()
    db.refresh(membership)
    return membership


def get_display_name(user: User) -> str:
    """
    Имя героя с premium-эмодзи, если он активен.
    Единая точка, чтобы кастомный emoji показывался консистентно
    везде (профиль, лидерборд, состав гильдии, объявления в группе),
    а не только в паре мест, как было раньше.
    """
    if is_personal_premium_active(user) and user.custom_emoji:
        return f"{user.custom_emoji} {user.hero_name}"
    return user.hero_name


# ── Личный Premium со сроком действия ─────────────────────────

PERSONAL_PREMIUM_DEFAULT_DAYS = 90  # 3 месяца


def is_personal_premium_active(user: User) -> bool:
    """
    True, если Premium сейчас активен.
    premium_until is None + is_premium=True трактуется как "бессрочный"
    Premium, выданный до введения срока действия (обратная совместимость).
    """
    if not user.is_premium:
        return False
    if user.premium_until is None:
        return True
    return user.premium_until > datetime.now()


def grant_personal_premium(db: Session, user: User,
                           days: int = PERSONAL_PREMIUM_DEFAULT_DAYS) -> User:
    """Выдаёт/продлевает личный Premium на `days` дней от текущей даты
    (или от даты окончания, если Premium уже активен и ещё не истёк)."""
    now = datetime.now()
    if user.is_premium and user.premium_until and user.premium_until > now:
        user.premium_until = user.premium_until + timedelta(days=days)
    else:
        user.premium_until = now + timedelta(days=days)
    user.is_premium = True
    user.premium_expiry_notified = False
    db.commit()
    db.refresh(user)
    return user


def revoke_personal_premium(db: Session, user: User) -> User:
    user.is_premium = False
    user.premium_until = None
    user.premium_expiry_notified = False
    db.commit()
    db.refresh(user)
    return user


def get_expiring_premium_users(db: Session, within_days: int = 3) -> list[User]:
    """Пользователи, у которых Premium истекает в течение `within_days` дней
    и уведомление ещё не отправлялось."""
    now = datetime.now()
    soon = now + timedelta(days=within_days)
    return (
        db.query(User)
        .filter(
            User.is_premium.is_(True),
            User.premium_until.isnot(None),
            User.premium_until > now,
            User.premium_until <= soon,
            User.premium_expiry_notified.is_(False),
        )
        .all()
    )


def get_expired_premium_users(db: Session) -> list[User]:
    """Пользователи с истёкшим сроком Premium, у которых он ещё не снят."""
    now = datetime.now()
    return (
        db.query(User)
        .filter(
            User.is_premium.is_(True),
            User.premium_until.isnot(None),
            User.premium_until <= now,
        )
        .all()
    )


def mark_premium_expiry_notified(db: Session, user: User) -> User:
    user.premium_expiry_notified = True
    db.commit()
    db.refresh(user)
    return user
