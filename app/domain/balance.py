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

from app.domain.enums import QuestDifficulty, QuestType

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

# Репутация и XP разведены по источникам (см. обсуждение в чате: глобальный
# лидерборд по репутации и по XP иначе были бы почти зеркальны). XP — чистый
# личный объём выполненных дел, не зависит от типа квеста. Репутация —
# больше отражает социальную/групповую активность:
#   - групповой квест даёт больше репутации, чем соло, при той же сложности
#     (см. GROUP_QUEST_REPUTATION_MULTIPLIER, применяется в base_reward_for);
#   - подтверждающий голос за чужой квест тоже даёт немного репутации
#     голосующему (см. VOTE_REPUTATION_REWARD, app/bot/handlers/quest.py) —
#     только за "да", не за "нет", чтобы не поощрять токсичное отклонение.
# Соло-квесты возвращают ТЕ ЖЕ числа, что и до этого разведения — обратная
# совместимость по балансу для существующих пользователей полная.
GROUP_QUEST_REPUTATION_MULTIPLIER = 1.5
VOTE_REPUTATION_REWARD = 2


def base_reward_for(difficulty: str, quest_type: str = QuestType.SOLO.value) -> tuple[int, int]:
    """Возвращает (очки_репутации, xp) для данной сложности и типа квеста."""
    diff = str(difficulty)
    points, xp = DIFFICULTY_POINTS[diff], DIFFICULTY_XP[diff]
    if str(quest_type) == QuestType.GROUP.value:
        points = round(points * GROUP_QUEST_REPUTATION_MULTIPLIER)
    return points, xp


# ── Уровни персонажа ─────────────────────────────────────────

# level -> минимальный XP для этого уровня. Названия уровней ("Новобранец",
# "Авантюрист"...) НЕ здесь — они локализованы, см. LEVEL_NAMES в каждом
# файле app/bot/locales/*.py (ключи там — те же номера уровней).
#
# Уровни 1-5 — оригинальные пороги, НЕ менялись (обратная совместимость: у
# кого уже накоплен такой XP, уровень не съедет). Уровни 6-30 — новые,
# добавлены потому что раньше макс. уровень (1000 XP) долетал за 4-5 дней
# упорной игры — прогресс заканчивался почти сразу после старта. Кривая
# намеренно замедляется к концу: топ-уровень (30) при интенсивной игре
# (~3 хард-квеста/день) потребует около 1.5-2 лет — глобальный лидерборд по
# XP теперь имеет реальный долгосрочный потолок, а не упирается в него за
# неделю.
XP_PER_LEVEL: dict[int, int] = {
    1: 0, 2: 100, 3: 250, 4: 500, 5: 1000,
    6: 1600, 7: 2400, 8: 3500, 9: 5000, 10: 7000,
    11: 9500, 12: 12500, 13: 16000, 14: 20000, 15: 24500,
    16: 29500, 17: 35000, 18: 41000, 19: 47500, 20: 54500,
    21: 62000, 22: 70000, 23: 78500, 24: 87500, 25: 97000,
    26: 107000, 27: 117500, 28: 128500, 29: 140000, 30: 152000,
}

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
    (601, 1000),
    (1001, 1500),
    (1501, 2200),
    (2201, 3200),
    (3201, 4800),
    (4801, 7000),
    (7001, 999_999),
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

# Рефералка: подтверждённый реферал = зарегистрировался по ссылке И выполнил
# хотя бы 1 квест (см. user_service.count_confirmed_referrals). Пороги для
# титулов — коды/названия титулов в app/domain/rewards.py::REFERRAL_RULES.
REFERRAL_MILESTONES = (1, 5, 15, 30)


# ── Premium и донаты ──────────────────────────────────────────

PERSONAL_PREMIUM_STARS = 99
PERSONAL_PREMIUM_DEFAULT_DAYS = 90

GUILD_PREMIUM_STARS = 199
GUILD_PREMIUM_DAYS = 30

PREMIUM_EXPIRY_WARNING_DAYS = 3

# Дни до истечения Premium (личный И гильдийный), когда шлём напоминание.
# Дата-based дедупликация вместо флага "уже уведомлён" — джоба раз в сутки,
# значит один день = одно окно = одно уведомление естественно, без риска
# рассинхронизации флага (см. user_service.get_users_with_premium_expiring_in).
PREMIUM_REMINDER_DAYS = (3, 2, 1)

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
