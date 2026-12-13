"""
Сервис квестов.

Отличия от оригинала (`bot/services/quest_service.py`):
- нет `db.commit()`/`db.refresh()` внутри — коммитит `session_scope()`.
- `DIFFICULTY_POINTS`/`DIFFICULTY_XP` берутся из `app/domain/balance`, а не
  импортом из `bot/locales/ru.py` (см. PROGRESS.md — это был главный найденный
  баг оригинальной архитектуры: баланс игры зависел от русской локали).
- добавлена `complete_quest_and_reward()` / `fail_quest_and_penalize()` —
  раньше вся эта оркестровка (применить награду, обновить стрик, проверить
  автовыдачу, обновить win_streak гильдии, залогировать событие) была
  на 40+ строк размазана прямо в хендлере `handle_vote` (bot/handlers/quest.py).
  Теперь хендлер только вызывает один сервисный метод и форматирует ответ —
  вся бизнес-логика в одном тестируемом месте.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.guild import Guild
from app.db.models.quest import Quest
from app.db.models.quest_vote import QuestVote
from app.db.models.user import User
from app.domain import balance, effects
from app.domain.enums import QuestDifficulty, QuestStatus, QuestType
from app.services import guild_service, item_service, rewards_service, user_service


# ── Базовые CRUD-операции ─────────────────────────────────────

def create_quest(
    db: Session, user_id: int, guild_id: int, title: str, difficulty: str,
    deadline: datetime, description: str | None = None,
    quest_type: str = QuestType.SOLO.value,
) -> Quest:
    points, xp = balance.base_reward_for(difficulty, quest_type)
    quest = Quest(
        user_id=user_id, guild_id=guild_id, title=title, description=description,
        difficulty=str(difficulty), reward_points=points, xp_reward=xp,
        deadline=deadline, status=QuestStatus.ACTIVE.value, quest_type=str(quest_type),
    )
    db.add(quest)
    db.flush()
    return quest


def get_active_quests(db: Session, user_id: int) -> list[Quest]:
    return list(
        db.scalars(
            select(Quest)
            .where(
                Quest.user_id == user_id,
                Quest.status.in_([QuestStatus.ACTIVE.value, QuestStatus.PENDING_REVIEW.value]),
            )
            .order_by(Quest.deadline.asc())
        )
    )


def get_quest_by_id(db: Session, quest_id: int) -> Quest | None:
    return db.get(Quest, quest_id)


def submit_for_review(db: Session, quest: Quest, proof_type: str, proof_content: str) -> Quest:
    quest.status = QuestStatus.PENDING_REVIEW.value
    quest.proof_type = str(proof_type)
    quest.proof_content = proof_content
    return quest


def mark_notified(db: Session, quest: Quest) -> Quest:
    quest.notified = 1
    return quest


def set_vote_message_id(db: Session, quest: Quest, message_id: int) -> Quest:
    quest.vote_message_id = message_id
    return quest


def get_overdue_unnotified(db: Session) -> list[Quest]:
    now = datetime.now()
    return list(
        db.scalars(
            select(Quest).where(
                Quest.status == QuestStatus.ACTIVE.value, Quest.notified == 0, Quest.deadline <= now,
            )
        )
    )


def add_vote(db: Session, quest_id: int, voter_id: int, vote: bool) -> QuestVote | None:
    """
    Возвращает None (голос не принят), если: 1) уже голосовал, 2) квест не в
    статусе PENDING_REVIEW. Второе — защита от задвоения награды: без неё
    голос на уже COMPLETED/FAILED квесте мог бы повторно перевести yes_votes
    >= votes_needed и вызвать complete_quest_and_reward второй раз (см.
    quest.py::handle_vote, где есть та же проверка на уровне хендлера — тут
    дублируем на уровне сервиса на случай других вызывающих путей в будущем).
    """
    quest = db.get(Quest, quest_id)
    if not quest or quest.status != QuestStatus.PENDING_REVIEW.value:
        return None
    existing = db.scalar(
        select(QuestVote).where(QuestVote.quest_id == quest_id, QuestVote.voter_id == voter_id)
    )
    if existing:
        return None
    qv = QuestVote(quest_id=quest_id, voter_id=voter_id, vote=vote)
    db.add(qv)
    db.flush()
    return qv


def count_votes(db: Session, quest_id: int) -> tuple[int, int]:
    """Возвращает (подтверждений, отклонений)."""
    votes = list(db.scalars(select(QuestVote).where(QuestVote.quest_id == quest_id)))
    yes = sum(1 for v in votes if v.vote)
    no = sum(1 for v in votes if not v.vote)
    return yes, no


def get_weekly_completed(db: Session, guild_id: int) -> list[Quest]:
    week_ago = datetime.now() - timedelta(days=balance.WEEKLY_STATS_WINDOW_DAYS)
    return list(
        db.scalars(
            select(Quest).where(
                Quest.guild_id == guild_id, Quest.status == QuestStatus.COMPLETED.value,
                Quest.created_at >= week_ago,
            )
        )
    )


def count_hard_completed(db: Session, user_id: int) -> int:
    return db.scalar(
        select(func.count()).select_from(Quest).where(
            Quest.user_id == user_id, Quest.difficulty == QuestDifficulty.HARD.value,
            Quest.status == QuestStatus.COMPLETED.value,
        )
    ) or 0


def get_quests_in_deadline_window(db: Session, window_start: datetime, window_end: datetime) -> list[Quest]:
    return list(
        db.scalars(
            select(Quest).where(
                Quest.status == QuestStatus.ACTIVE.value,
                Quest.deadline >= window_start, Quest.deadline <= window_end,
            )
        )
    )


def get_votes_needed(db: Session, guild_id: int, difficulty: str) -> int:
    return guild_service.get_votes_needed(db, guild_id, difficulty)


# ── Оркестрация: подтверждение / отклонение квеста ────────────

@dataclass
class QuestCompletionResult:
    quest: Quest
    author: User
    guild: Guild
    reputation_gained: int
    xp_gained: int
    new_streak: int
    new_win_streak: int
    new_titles: list[dict] = field(default_factory=list)
    new_cards: list[dict] = field(default_factory=list)
    leaderboard_rewards: list[dict] = field(default_factory=list)
    new_achievement_codes: list[str] = field(default_factory=list)
    referrer_new_titles: list[dict] = field(default_factory=list)
    referrer_telegram_id: int | None = None
    referrer_language_code: str | None = None


def complete_quest_and_reward(db: Session, quest: Quest, author: User, guild: Guild) -> QuestCompletionResult:
    """
    Полная оркестровка подтверждения квеста: статус, награда (с учётом
    эффектов снаряжения/питомцев — см. app/domain/effects), стрик, win_streak
    гильдии, автовыдача титулов/карточек/достижений, лидерборд, событие в ленте.
    Раньше это было размазано по `handle_vote` в хендлере — хендлер теперь
    вызывает только эту функцию и форматирует уведомления по результату.
    """
    equipped_effects = item_service.get_equipped_effects(db, author.id)
    final_reputation, final_xp = effects.apply_reward_modifiers(
        quest.reward_points, quest.xp_reward, equipped_effects,
    )

    quest.status = QuestStatus.COMPLETED.value
    user_service.add_reputation_and_xp(db, author, final_reputation, final_xp)
    user_service.update_streak(db, author)

    hard_done = count_hard_completed(db, author.id)
    context = rewards_service.build_context(author, hard_done)
    reward_result = rewards_service.check_quest_rewards(db, author, context)
    achievement_codes = rewards_service.check_achievements(db, author, context)
    leaderboard_rewards = rewards_service.check_leaderboard_rewards(db, guild.id) if guild else []
    new_win_streak = guild_service.increment_win_streak(db, guild) if guild else 0

    if guild:
        guild_service.log_event(db, guild.id, "quest_completed", user_id=author.id, quest_id=quest.id)

    # Рефералка: "подтверждение" реферала — это именно ПЕРВЫЙ выполненный им
    # квест (quests_done уже инкрементирован строкой add_reputation_and_xp
    # выше, поэтому == 1 здесь значит "только что стал 1"). Проверяем титулы
    # РЕФЕРЕРА, а не самого author — см. domain/rewards.REFERRAL_RULES.
    referrer_new_titles: list[dict] = []
    referrer_telegram_id = None
    referrer_language_code = None
    if author.referred_by_user_id is not None and author.quests_done == 1:
        referrer = user_service.get_user_by_id(db, author.referred_by_user_id)
        if referrer:
            confirmed = user_service.count_confirmed_referrals(db, referrer.id)
            referrer_new_titles = rewards_service.check_referral_rewards(db, referrer.id, confirmed)
            if referrer_new_titles:
                referrer_telegram_id = referrer.telegram_user_id
                referrer_language_code = referrer.language_code

    return QuestCompletionResult(
        quest=quest, author=author, guild=guild,
        reputation_gained=final_reputation, xp_gained=final_xp,
        new_streak=author.current_streak, new_win_streak=new_win_streak,
        new_titles=reward_result["titles"], new_cards=reward_result["cards"],
        leaderboard_rewards=leaderboard_rewards, new_achievement_codes=achievement_codes,
        referrer_new_titles=referrer_new_titles, referrer_telegram_id=referrer_telegram_id,
        referrer_language_code=referrer_language_code,
    )


def reject_quest(db: Session, quest: Quest, author: User, guild: Guild) -> None:
    """Квест отклонён голосованием гильдии (не путать с fail_quest_deadline — истечение дедлайна)."""
    quest.status = QuestStatus.FAILED.value
    user_service.increment_failed(db, author)
    if guild:
        guild_service.log_event(db, guild.id, "quest_rejected", user_id=author.id, quest_id=quest.id)


def fail_quest_deadline(db: Session, quest: Quest, author: User, guild: Guild) -> None:
    """
    Квест провален по истечении дедлайна (пользователь сам сообщил о провале
    или сработал планировщик). В отличие от отклонения голосованием — та же
    механика: статус failed, quests_failed++, win_streak гильдии сбрасывается.
    Стрик пользователя (current_streak) НЕ сбрасывается — так было и в
    оригинале (см. PROGRESS.md), сознательно сохранено такое поведение.
    """
    quest.status = QuestStatus.FAILED.value
    user_service.increment_failed(db, author)
    if guild:
        guild_service.reset_win_streak(db, guild)
        guild_service.log_event(db, guild.id, "quest_failed", user_id=author.id, quest_id=quest.id)
