"""
Декларативный движок правил автонаграждения.

В оригинале (`bot/services/auto_rewards.py`) правила были жёстко зашиты
списком `(условие, title_code, card_code)` внутри функции
`check_quest_rewards`. Добавление сезонного пропуска или награды за питомца
означало бы либо раздувать этот список ещё сильнее, либо копировать функцию.

Здесь правило — это данные (`RewardRule`), а не код. `RewardContext` — это
"снимок" состояния пользователя на момент проверки (не ORM-объект: не тянет
за собой сессию БД, поэтому легко тестируется без базы). Добавление новой
награды в будущем (сезонный пропуск, питомец за N выполненных квестов) — это
одна новая запись в `QUEST_COMPLETION_RULES` или `LEADERBOARD_RULES`, без
изmenений в остальном коде.

Фактическая выдача (запись в БД, идемпотентность "уже выдано") — в
`app/services/rewards_service.py`, который использует этот модуль только
для вопроса "какие правила сейчас выполняются", не проверяя условия сам.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from app.domain.enums import ItemType
from app.domain import balance


@dataclass(frozen=True)
class RewardContext:
    """Снимок состояния пользователя, нужный для проверки правил наград."""

    quests_done: int
    current_streak: int
    hard_quests_completed: int
    reputation: int
    level: int
    confirmed_referrals: int = 0


@dataclass(frozen=True)
class RewardRule:
    code: str                      # уникальный код правила (для логов/диагностики)
    item_type: str                 # ItemType — что выдаём
    item_code: str                 # код предмета в каталоге (ItemCatalog.code)
    condition: Callable[[RewardContext], bool]
    description: str = ""


# ── Правила, срабатывающие после подтверждения выполнения квеста ─────

QUEST_COMPLETION_RULES: list[RewardRule] = [
    RewardRule("first_quest_card", ItemType.CARD, "beginning",
               lambda c: c.quests_done >= 1, "Первый выполненный квест"),
    RewardRule("streak_7_title", ItemType.TITLE, "streak_champion",
               lambda c: c.current_streak >= 7, "Стрик 7 дней подряд"),
    RewardRule("streak_7_card", ItemType.CARD, "streak_fire",
               lambda c: c.current_streak >= 7, "Стрик 7 дней подряд"),
    RewardRule("streak_30_title", ItemType.TITLE, "streak_legend",
               lambda c: c.current_streak >= 30, "Стрик 30 дней подряд"),
    RewardRule("hard_first_card", ItemType.CARD, "hard_diamond",
               lambda c: c.hard_quests_completed >= 1, "Первый Hard-квест"),
    RewardRule("hard_5_title", ItemType.TITLE, "hard_slayer",
               lambda c: c.hard_quests_completed >= 5, "5 Hard-квестов"),
    RewardRule("quests_10_title", ItemType.TITLE, "guild_veteran",
               lambda c: c.quests_done >= 10, "10 выполненных квестов"),
    RewardRule("quests_10_card", ItemType.CARD, "veteran_shield",
               lambda c: c.quests_done >= 10, "10 выполненных квестов"),
    RewardRule("quests_25_card", ItemType.CARD, "legend_crown",
               lambda c: c.quests_done >= 25, "25 выполненных квестов"),
    RewardRule("quests_100_title", ItemType.TITLE, "centurion",
               lambda c: c.quests_done >= 100, "100 выполненных квестов"),
    RewardRule("reputation_500_title", ItemType.TITLE, "reputation_master",
               lambda c: c.reputation >= 500, "500 очков репутации"),
    RewardRule("level_5_title", ItemType.TITLE, "level_max",
               lambda c: c.level >= 5, "Достигнут 5 уровень"),

    # ── Карточки за уровни (отдельная группа, не смешана с репутацией) ──
    # Только 3 порога, не на каждый уровень — иначе карточек станет больше,
    # чем игрок успевает разглядывать (см. обсуждение в чате: "не слишком
    # налегай"). Картинки под коды level_10_card/level_20_card/level_30_card
    # нужно загрузить через /add_card — без этого правило просто ничего не
    # выдаст (безопасно, не падает, см. rewards_service._safe_grant).
    RewardRule("level_10_card", ItemType.CARD, "level_10_card",
               lambda c: c.level >= 10, "Достигнут 10 уровень"),
    RewardRule("level_20_card", ItemType.CARD, "level_20_card",
               lambda c: c.level >= 20, "Достигнут 20 уровень"),
    RewardRule("level_30_card", ItemType.CARD, "level_30_card",
               lambda c: c.level >= 30, "Достигнут 30 уровень (максимум)"),

    # ── Карточки за репутацию (отдельная группа от уровней) ──
    # Пороги выровнены по новым тирам репутации (balance.REPUTATION_TITLE_TIERS).
    # Коды: reputation_1000_card/reputation_3200_card/reputation_7000_card —
    # тоже требуют /add_card с картинкой перед тем, как реально начнут выдаваться.
    RewardRule("reputation_1000_card", ItemType.CARD, "reputation_1000_card",
               lambda c: c.reputation >= 1000, "1000 очков репутации"),
    RewardRule("reputation_3200_card", ItemType.CARD, "reputation_3200_card",
               lambda c: c.reputation >= 3200, "3200 очков репутации"),
    RewardRule("reputation_7000_card", ItemType.CARD, "reputation_7000_card",
               lambda c: c.reputation >= 7000, "7000 очков репутации"),
]

# Достижения (Achievement) — отдельная сущность от Item (это просто "бейджи"
# без каталога, см. db/models/achievement.py), но тоже описываются правилами,
# чтобы пороги не жили ещё и в achievement_service.py дублем к balance.py.
ACHIEVEMENT_RULES: list[RewardRule] = [
    RewardRule(f"quests_{n}", "achievement", f"quests_{n}",
               (lambda n: (lambda c: c.quests_done >= n))(n), f"{n} квестов")
    for n in balance.ACHIEVEMENT_QUEST_COUNTS
] + [
    RewardRule(f"streak_{n}", "achievement", f"streak_{n}",
               (lambda n: (lambda c: c.current_streak >= n))(n), f"Стрик {n} дней")
    for n in balance.ACHIEVEMENT_STREAKS
] + [
    RewardRule("reputation_100", "achievement", "reputation_100",
               lambda c: c.reputation >= balance.ACHIEVEMENT_REPUTATION,
               f"{balance.ACHIEVEMENT_REPUTATION} репутации"),
]

# ── Рефералка: титулы за подтверждённых приглашённых ──────────────────
# Коды/названия — в rewards_service.TITLE_SEED (там же остальные титулы,
# засеиваются автоматически при старте, картинка не нужна). Пороги — в
# balance.REFERRAL_MILESTONES. Проверяется НЕ у самого пригласившего в
# момент его собственного действия, а у РЕФЕРЕРА в момент, когда
# ПРИГЛАШЁННЫЙ выполняет свой первый квест — см.
# quest_service.py::complete_quest_and_reward и user_service.count_confirmed_referrals.
REFERRAL_TITLE_CODES: dict[int, str] = {
    1: "referral_bard",
    5: "referral_procrastination_boss",
    15: "referral_recruiter_legend",
    30: "referral_productivity_shepherd",
}
REFERRAL_RULES: list[RewardRule] = [
    RewardRule(f"referral_{n}", ItemType.TITLE, REFERRAL_TITLE_CODES[n],
               (lambda n: (lambda c: c.confirmed_referrals >= n))(n), f"{n} подтверждённых рефералов")
    for n in balance.REFERRAL_MILESTONES
]


def matching_rules(context: RewardContext, rules: list[RewardRule]) -> list[RewardRule]:
    """Возвращает подмножество правил, условие которых выполнено сейчас."""
    return [rule for rule in rules if rule.condition(context)]


# ── Правило для топ-3 лидерборда гильдии (без условия — применяется к первым
#    трём местам списка, отсортированного вызывающей стороной) ────────

LEADERBOARD_TOP3_ITEM = RewardRule(
    "top3_leaderboard", ItemType.CARD, "top_guild",
    condition=lambda c: True,
    description="Топ-3 гильдии на конец недели",
)

# ── Early bird — награда первым N участникам гильдии ─────────────────

EARLY_BIRD_MEMBER_LIMIT = 10
EARLY_BIRD_RULE = RewardRule(
    "early_bird", ItemType.TITLE, "early_bird",
    condition=lambda c: True,  # условие по количеству участников проверяется отдельно (не по RewardContext)
    description=f"Один из первых {EARLY_BIRD_MEMBER_LIMIT} участников гильдии",
)
