"""
Игровой баланс: очки, опыт, уровни, титулы по репутации, пороги голосования,
цены доната.

ВАЖНО: раньше эти числа жили внутри `bot/locales/ru.py` и импортировались
сервисным слоем оттуда (`from bot.locales.ru import DIFFICULTY_POINTS`).
Это означало, что баланс игры был технически привязан к русской локали,
а остальные 4 языка могли (случайно) держать другие числа — наградa за
одно и то же действие могла отличаться в зависимости от языка пользователя.

Здесь баланс не зависит от языка вообще. Локали (app/bot/locales/*) содержат
только текст и обращаются сюда за числами, когда нужно показать их пользователю
(например, "нужно 500 XP до следующего уровня").

Это же единственное место, которое нужно менять при балансировке экономики
после добавления снаряжения/питомцев — сами модификаторы применяются поверх
этих базовых значений в `domain/effects.py`, не изменяя их.
"""
from __future__ import annotations

from app.domain.enums import QuestDifficulty

# ── Награды за квесты ────────────────────────────────────────

DIFFICULTY_POINTS: dict[str, int] = {
    QuestDifficulty.EASY: 10,
    QuestDifficulty.MEDIUM: 20,
    QuestDifficulty.HARD: 40,
}

DIFFICULTY_XP: dict[str, int] = {
    QuestDifficulty.EASY: 15,
    QuestDifficulty.MEDIUM: 35,
    QuestDifficulty.HARD: 70,
}


def base_reward_for(difficulty: str) -> tuple[int, int]:
    """Возвращает (очки_репутации, xp) для данной сложности квеста."""
    diff = str(difficulty)
    return DIFFICULTY_POINTS[diff], DIFFICULTY_XP[diff]


# ── Уровни персонажа ─────────────────────────────────────────

# level -> минимальный XP для этого уровня. Названия уровней ("Новобранец",
# "Авантюрист"...) НЕ здесь — они локализованы, см. LEVEL_NAMES в каждом
# файле app/bot/locales/*.py (ключи там — те же номера уровней 1..5).
XP_PER_LEVEL: dict[int, int] = {1: 0, 2: 100, 3: 250, 4: 500, 5: 1000}

MAX_LEVEL = max(XP_PER_LEVEL)


def level_for_xp(xp: int) -> int:
    """Вычисляет уровень персонажа по накопленному XP."""
    level = 1
    for lvl, required_xp in sorted(XP_PER_LEVEL.items(), reverse=True):
        if xp >= required_xp:
            level = lvl
            break
    return level


def xp_needed_for_next_level(current_level: int) -> int | None:
    """XP, необходимый для следующего уровня, или None если уровень максимальный."""
    return XP_PER_LEVEL.get(current_level + 1)


# ── Титулы по репутации (не путать с ItemCatalog/UserItem — это авто-звание
#    для отображения, показывается всегда, в отличие от кастомных титулов
#    из инвентаря, которые нужно явно выбрать) ─────────────────

# (мин_репутация, макс_репутация) — БЕЗ названия: название локализовано,
# см. REPUTATION_TITLE_NAMES в app/bot/locales/*.py (тот же порядок тиров).
REPUTATION_TITLE_TIERS: list[tuple[int, int]] = [
    (0, 50),
    (51, 150),
    (151, 300),
    (301, 600),
    (601, 999_999),
]


def reputation_tier_index(reputation: int) -> int:
    """Индекс тира титула по репутации (0..len(REPUTATION_TITLE_TIERS)-1) — локаль сама подставляет название по этому индексу."""
    for i, (low, high) in enumerate(REPUTATION_TITLE_TIERS):
        if low <= reputation <= high:
            return i
    return len(REPUTATION_TITLE_TIERS) - 1


def next_reputation_tier_threshold(reputation: int) -> tuple[int, int] | None:
    """(нужная_репутация, индекс_тира) для следующего ещё не достигнутого титула, либо None если это максимальный тир."""
    for i, (low, high) in enumerate(REPUTATION_TITLE_TIERS):
        if reputation < low:
            return low, i
    return None



# ── Голосование за выполнение квеста ─────────────────────────

SMALL_GUILD_MEMBER_THRESHOLD = 20
SMALL_GUILD_VOTES_NEEDED = 2

LARGE_GUILD_VOTES_NEEDED: dict[str, int] = {
    QuestDifficulty.EASY: 3,
    QuestDifficulty.MEDIUM: 5,
    QuestDifficulty.HARD: 8,
}


def votes_needed(active_member_count: int, difficulty: str) -> int:
    """
    Правило: < 20 активных участников -> 2 голоса на любую сложность.
    >= 20 -> зависит от сложности.
    """
    if active_member_count < SMALL_GUILD_MEMBER_THRESHOLD:
        return SMALL_GUILD_VOTES_NEEDED
    return LARGE_GUILD_VOTES_NEEDED.get(str(difficulty), 3)


ACTIVE_MEMBER_WINDOW_DAYS = 30
INACTIVE_MEMBER_WARNING_DAYS = 3
WEEKLY_STATS_WINDOW_DAYS = 7


# ── Достижения (пороги, коды описаны в rewards.py) ───────────

ACHIEVEMENT_QUEST_COUNTS = (1, 5, 10, 25)
ACHIEVEMENT_STREAKS = (3, 7, 30)
ACHIEVEMENT_REPUTATION = 100


# ── Premium и донаты ──────────────────────────────────────────

PERSONAL_PREMIUM_STARS = 99
PERSONAL_PREMIUM_DEFAULT_DAYS = 90

GUILD_PREMIUM_STARS = 199
GUILD_PREMIUM_DAYS = 30

PREMIUM_EXPIRY_WARNING_DAYS = 3

COFFEE_DONATION_OPTIONS_STARS = (15, 30, 50)


# ── Медиатека гильдии ─────────────────────────────────────────

MAX_GUILD_MEDIA_PER_TYPE = 10  # лимит GIF на тип для Premium-гильдий


# ── Ежедневные обязательства (Daily Commitments) ──────────────
# Отдельная от квестов система — см. app/db/models/commitment.py.
# Философия: не мотивация, а честность перед собой и гильдией.

COMMITMENT_LIMIT_PER_USER = 2  # намеренно мало — см. PROGRESS.md обоснование
COMMITMENT_XP_REWARD = 5       # меньше любого квеста (easy=15) — это не квест
COMMITMENT_CHECKIN_HOUR = 19   # фиксированное время для всех (пока нет ресурсов
                                # на персональное расписание — см. PROGRESS.md)
COMMITMENT_CHECKIN_MINUTE = 0
COMMITMENT_SNOOZE_HOURS = 1    # "напомнить позже" — ровно один раз в день
COMMITMENT_STREAK_MILESTONES = (7, 30, 100)  # для акцента в статистике/уведомлениях
