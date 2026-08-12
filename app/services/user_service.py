"""
Сервис пользователя.

Отличия от оригинального `bot/services/user_service.py`:
- функции больше не вызывают `db.commit()`/`db.refresh()` — коммит происходит
  один раз на границе `session_scope()` (см. app/db/session.py). Там, где
  вызывающему коду нужен id нового объекта сразу же (например, регистрация
  сразу создаёт Membership), используется `db.flush()`.
- нет работы с legacy `user.guild_id` — только `active_guild_id` + `memberships`.
- уровень считается через `app/domain/balance.level_for_xp`, а не хардкодом.
- премиум-константы читаются из `app/domain/balance`, а не объявлены заново.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.guild import Guild
from app.db.models.membership import Membership
from app.db.models.user import User
from app.domain import balance
from app.domain.enums import GuildRole, ItemType
from app.services import item_service


def get_user_by_telegram_id(db: Session, telegram_user_id: int) -> User | None:
    return db.scalar(select(User).where(User.telegram_user_id == telegram_user_id))


def get_user_by_hero_name(db: Session, hero_name: str) -> User | None:
    return db.scalar(select(User).where(User.hero_name == hero_name))


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def create_user(
    db: Session, telegram_user_id: int, hero_name: str, motivation: str,
    main_goal: str, language_code: str = "ru", referred_by_user_id: int | None = None,
) -> User:
    user = User(
        telegram_user_id=telegram_user_id, hero_name=hero_name,
        motivation=motivation, main_goal=main_goal, language_code=language_code,
        referred_by_user_id=referred_by_user_id,
    )
    db.add(user)
    db.flush()  # нужен user.id сразу для последующего join_guild в том же scope
    return user


# ── Рефералка ─────────────────────────────────────────────────

def count_confirmed_referrals(db: Session, referrer_id: int) -> int:
    """
    "Подтверждённый" реферал = зарегистрировался по ссылке И выполнил хотя бы
    1 квест (quests_done >= 1). Специально не отдельный счётчик — считается
    на лету, чтобы не было риска рассинхронизации (см. обсуждение в чате).
    """
    return db.scalar(
        select(func.count()).select_from(User).where(
            User.referred_by_user_id == referrer_id, User.quests_done >= 1,
        )
    ) or 0


def get_referral_list(db: Session, referrer_id: int) -> list[User]:
    """Все приглашённые (включая ещё не подтвердивших — quests_done == 0) — для отображения в профиле."""
    return list(
        db.scalars(
            select(User).where(User.referred_by_user_id == referrer_id).order_by(User.created_at.asc())
        )
    )


def join_guild(db: Session, user: User, guild: Guild, role: str = GuildRole.MEMBER.value) -> Membership:
    existing = db.scalar(
        select(Membership).where(Membership.user_id == user.id, Membership.guild_id == guild.id)
    )
    if existing:
        return existing

    membership = Membership(user_id=user.id, guild_id=guild.id, role=role)
    db.add(membership)
    user.active_guild_id = guild.id
    db.flush()
    return membership


def set_active_guild(db: Session, user: User, guild_id: int) -> User:
    user.active_guild_id = guild_id
    return user


def ensure_active_guild(db: Session, user: User) -> bool:
    """Если у пользователя нет активной гильдии, но есть membership — восстанавливает. Возвращает, есть ли теперь активная гильдия."""
    if user.active_guild_id is not None:
        return True

    latest_membership = db.scalar(
        select(Membership)
        .where(Membership.user_id == user.id)
        .order_by(Membership.id.desc())
    )
    if not latest_membership:
        return False

    user.active_guild_id = latest_membership.guild_id
    return True


def get_user_guilds(db: Session, user: User) -> list[Membership]:
    return list(db.scalars(select(Membership).where(Membership.user_id == user.id)))


def get_membership(db: Session, user_id: int, guild_id: int) -> Membership | None:
    return db.scalar(
        select(Membership).where(Membership.user_id == user_id, Membership.guild_id == guild_id)
    )


def set_role(db: Session, membership: Membership, role: str) -> Membership:
    membership.role = role
    return membership


# ── Прогресс: XP, репутация, уровень, стрик ──────────────────

def add_reputation_and_xp(db: Session, user: User, points: int, xp: int) -> User:
    """
    Начисляет уже ИТОГОВЫЕ (после применения эффектов снаряжения/питомцев,
    см. app/domain/effects.py) очки репутации и XP, пересчитывает уровень.
    Вызывающая сторона (quest_service) отвечает за то, чтобы points/xp сюда
    приходили уже с учётом бонусов — этот сервис их не пересчитывает.
    """
    user.reputation += points
    user.xp += xp
    user.quests_done += 1
    user.level = balance.level_for_xp(user.xp)
    return user


def add_reputation_only(db: Session, user: User, points: int) -> User:
    """
    Чистая репутация без XP и без инкремента quests_done — для действий,
    которые не являются выполнением квеста (например, подтверждающий голос
    за чужой квест, см. app/bot/handlers/quest.py::handle_vote и
    balance.VOTE_REPUTATION_REWARD). Использовать add_reputation_and_xp() тут
    было бы багом: она инкрементирует user.quests_done, что исказило бы
    статистику голосующего, который квест не выполнял, а только проголосовал.
    """
    user.reputation += points
    return user


def add_commitment_xp(db: Session, user: User, xp: int) -> User:
    """
    Начисление XP за выполненное ежедневное обязательство. Намеренно ОТДЕЛЬНАЯ
    функция от add_reputation_and_xp(): та инкрементирует user.quests_done
    (счётчик именно квестов, используется в достижениях/статистике квестов) —
    обязательства на него влиять не должны, это независимая система.
    """
    user.xp += xp
    user.level = balance.level_for_xp(user.xp)
    return user


def increment_failed(db: Session, user: User) -> User:
    user.quests_failed += 1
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
    return user


def get_guild_leaderboard(db: Session, guild_id: int) -> list[User]:
    return list(
        db.scalars(
            select(User)
            .join(Membership, Membership.user_id == User.id)
            .where(Membership.guild_id == guild_id)
            .order_by(User.reputation.desc())
        )
    )


def get_guild_rank(db: Session, user: User) -> tuple[int, int] | None:
    """(место, всего участников) пользователя в его гильдии по репутации. None — если без гильдии."""
    if not user.active_guild_id:
        return None
    leaders = get_guild_leaderboard(db, user.active_guild_id)
    for i, member in enumerate(leaders, start=1):
        if member.id == user.id:
            return i, len(leaders)
    return None


def get_global_leaderboard(db: Session, order_by: str = "reputation", limit: int = 10) -> list[User]:
    """
    Топ игроков по всему боту (не только своей гильдии). order_by:
    "reputation" или "xp" — это ДВА разных топа, а не один и тот же список в
    двух видах: репутация теперь начисляется в основном за групповую/
    социальную активность (групповые квесты, подтверждающие голоса — см.
    balance.GROUP_QUEST_REPUTATION_MULTIPLIER/VOTE_REPUTATION_REWARD), а XP —
    за личный объём выполненных дел, независимо от типа квеста.
    """
    column = User.xp if order_by == "xp" else User.reputation
    return list(db.scalars(select(User).order_by(column.desc()).limit(limit)))


def get_display_name(user: User) -> str:
    """Имя героя с premium-эмодзи, если он активен — единая точка форматирования."""
    if is_personal_premium_active(user) and user.custom_emoji:
        return f"{user.custom_emoji} {user.hero_name}"
    return user.hero_name


# ── Личный Premium со сроком действия ─────────────────────────

def is_personal_premium_active(user: User) -> bool:
    """premium_until is None + is_premium=True => бессрочный (старые выдачи до введения срока)."""
    if not user.is_premium:
        return False
    if user.premium_until is None:
        return True
    return user.premium_until > datetime.now()


def grant_personal_premium(
    db: Session, user: User, days: int = balance.PERSONAL_PREMIUM_DEFAULT_DAYS,
) -> User:
    now = datetime.now()
    if user.is_premium and user.premium_until and user.premium_until > now:
        user.premium_until = user.premium_until + timedelta(days=days)
    else:
        user.premium_until = now + timedelta(days=days)
    user.is_premium = True
    user.premium_expiry_notified = False
    return user


def grant_streak_freeze(db: Session, user: User, count: int = 1) -> User:
    """Выдаёт count стрик-фризов (см. /give_freeze в admin.py). Авто-использование — commitment_service.apply_streak_freezes."""
    user.streak_freeze_available += count
    return user


def revoke_personal_premium(db: Session, user: User) -> User:
    """
    НАЙДЕННЫЙ БАГ: раньше эта функция снимала только is_premium/premium_until —
    карточка "premium" (выдаётся при покупке, см.
    rewards_service.grant_premium_card) и custom_emoji/personal_note
    (доступны только Premium, см. inventory.py::set_emoji/set_note) навсегда
    оставались у пользователя даже после истечения подписки. Теперь отзыв
    полный, идемпотентный (revoke_item безопасно вызывать, даже если карточки
    и не было — например, если Premium выдавали через /grant_premium ДО
    фикса, когда карточка не выдавалась вовсе).
    """
    user.is_premium = False
    user.premium_until = None
    user.custom_emoji = None
    user.personal_note = None
    item_service.revoke_item(db, user.id, ItemType.CARD, "premium")
    db.flush()  # сессия с autoflush=False — иначе немедленный запрос по items в том же scope этого не увидит
    return user


def get_users_with_premium_expiring_in(db: Session, days_before: int) -> list[User]:
    """
    Пользователи, чей Personal Premium истекает РОВНО через `days_before`
    дней (по календарной дате, без времени суток). Используется для
    напоминаний за balance.PREMIUM_REMINDER_DAYS (3/2/1 день) — см.
    scheduler/deadline_checker.py::check_premium_expiry.

    Дата-based подход вместо флага "уже уведомлён" (premium_expiry_notified —
    оставлено в схеме, но больше не используется для этой цели): джоба
    запускается раз в сутки, поэтому один день = одно окно = одно
    уведомление естественно, без риска рассинхронизации флага и без
    необходимости в трёх отдельных булевых полях под каждый порог.
    """
    now = datetime.now()
    target_date = (now + timedelta(days=days_before)).date()
    start = datetime.combine(target_date, datetime.min.time())
    end = start + timedelta(days=1)
    return list(
        db.scalars(
            select(User).where(
                User.is_premium.is_(True),
                User.premium_until >= start,
                User.premium_until < end,
            )
        )
    )


def get_expired_premium_users(db: Session) -> list[User]:
    now = datetime.now()
    return list(
        db.scalars(
            select(User).where(
                User.is_premium.is_(True),
                User.premium_until.isnot(None),
                User.premium_until <= now,
            )
        )
    )


def update_hero_name(db: Session, user: User, new_name: str) -> User:
    user.hero_name = new_name
    return user


def update_main_goal(db: Session, user: User, new_goal: str) -> User:
    user.main_goal = new_goal
    return user


def update_language(db: Session, user: User, language_code: str) -> User:
    user.language_code = language_code
    return user


def set_custom_emoji(db: Session, user: User, emoji: str) -> User:
    user.custom_emoji = emoji
    return user


def set_personal_note(db: Session, user: User, note: str) -> User:
    user.personal_note = note
    return user


def get_inactive_users(db: Session, days: int = balance.INACTIVE_MEMBER_WARNING_DAYS) -> list[User]:
    threshold = date.today() - timedelta(days=days)
    return list(
        db.scalars(
            select(User).where(User.last_completed_date <= threshold, User.active_guild_id.isnot(None))
        )
    )


def mark_premium_expiry_notified(db: Session, user: User) -> User:
    """
    УСТАРЕЛО: раньше единственный флаг "уже напомнили" (см. историю в git),
    теперь напоминания за 3/2/1 день считаются по датам без флага (см.
    get_users_with_premium_expiring_in). Оставлено НЕ используемым — только
    чтобы не ломать сторонний код, если он где-то ещё вызывает эту функцию;
    колонка premium_expiry_notified в БД тоже осталась (миграция для удаления
    неиспользуемой колонки не стоит риска ради косметики).
    """
    user.premium_expiry_notified = True
    return user
