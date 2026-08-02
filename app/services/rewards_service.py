"""
Сервис автонаграждения. Заменяет оригинальный `auto_rewards.py`.

Отличие от оригинала: сами условия ("сколько квестов нужно", "какой стрик")
здесь не описаны — они лежат декларативно в `app/domain/rewards.py`. Этот
модуль только:
  1) строит `RewardContext` из актуального состояния пользователя,
  2) спрашивает domain-слой, какие правила сейчас выполняются,
  3) идемпотентно выдаёт то, чего ещё нет (через item_service/achievement_service),
  4) НЕ выдаёт награду, если код отсутствует в каталоге — как и в оригинале,
     это осознанно: карточки требуют реального Telegram file_id картинки,
     который появляется только через /add_card в админке, поэтому их
     нельзя просто "засеять" при старте (в отличие от титулов — у них есть
     только текст, их сидировать безопасно).

Добавление новой награды в будущем (сезонный пропуск, питомец) не требует
правок этого файла — только новую запись в `domain/rewards.py` и (если это
титул/текстовый предмет без картинки) добавление в `TITLE_SEED` ниже.
"""
from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.db.models.user import User
from app.domain import rewards as reward_rules
from app.domain.enums import ItemType
from app.services import achievement_service, item_service

logger = logging.getLogger(__name__)

# Титулы не требуют внешних ассетов (только код/название/описание) —
# их можно безопасно засеять автоматически при старте бота.
TITLE_SEED: dict[str, tuple[str, str]] = {
    "streak_champion":   ("Чемпион серии",         "Стрик 7 дней подряд"),
    "streak_legend":     ("Легенда серии",         "Стрик 30 дней подряд"),
    "hard_slayer":       ("Убийца сложных квестов", "5 квестов сложности Hard"),
    "guild_veteran":     ("Ветеран гильдии",       "10 выполненных квестов"),
    "centurion":         ("Центурион",             "100 выполненных квестов"),
    "reputation_master": ("Мастер репутации",      "500 очков репутации"),
    "level_max":         ("Легенда гильдии",       "Достигнут 5 уровень"),
    "early_bird":        ("Ранняя пташка",         "Один из первых 10 в гильдии"),
    "referral_bard":                  ("Бард",                              "1 подтверждённый реферал"),
    "referral_procrastination_boss":  ("Главный по борьбе с Прокрастинацией", "5 подтверждённых рефералов"),
    "referral_recruiter_legend":      ("Легенда Вербовки",                  "15 подтверждённых рефералов"),
    "referral_productivity_shepherd": ("Пастырь Продуктивности",            "30 подтверждённых рефералов"),
}

# Карточки требуют реальную картинку (Telegram file_id) — автоматически их
# создать нельзя, только через /add_card с прикреплённым изображением.
# Список ниже — только для диагностики (см. get_missing_reward_codes(),
# используется командой /rewards_status в админке).
EXPECTED_CARD_CODES: dict[str, str] = {
    "beginning":      "Первый квест",
    "premium":        "Покровитель",
    "streak_fire":    "Огонь серии (7 дней)",
    "hard_diamond":   "Алмаз сложности (первый Hard)",
    "veteran_shield": "Щит ветерана (10 квестов)",
    "legend_crown":   "Корона легенды (25 квестов)",
    "top_guild":      "Топ-3 гильдии",
    "level_10_card":         "Уровень 10",
    "level_20_card":         "Уровень 20",
    "level_30_card":         "Уровень 30 (максимум)",
    "reputation_1000_card":  "1000 репутации",
    "reputation_3200_card":  "3200 репутации",
    "reputation_7000_card":  "7000 репутации",
}


def seed_default_titles(db: Session) -> list[str]:
    """Идемпотентно добавляет в каталог отсутствующие титулы. Возвращает добавленные коды."""
    added = []
    for code, (name, description) in TITLE_SEED.items():
        if not item_service.get_item_info(db, ItemType.TITLE, code):
            item_service.add_to_catalog(db, ItemType.TITLE, code, name, description=description)
            added.append(code)
    return added


def get_missing_reward_codes(db: Session) -> dict:
    """
    {"titles": [...], "cards": [...]} — коды, используемые правилами наград,
    но отсутствующие в каталоге. Пока код отсутствует, награда не выдаётся —
    это не ошибка, а не хватает данных (для карточек — не загружена картинка).
    """
    missing_titles = [c for c in TITLE_SEED if not item_service.get_item_info(db, ItemType.TITLE, c)]
    missing_cards = [c for c in EXPECTED_CARD_CODES if not item_service.get_item_info(db, ItemType.CARD, c)]
    return {"titles": missing_titles, "cards": missing_cards}


def _safe_grant(db: Session, user_id: int, item_type: str, item_code: str) -> dict | None:
    """Выдаёт предмет, только если он есть в каталоге. Возвращает инфо о выдаче для уведомления, либо None."""
    info = item_service.get_item_info(db, item_type, item_code)
    if not info:
        logger.warning(
            "rewards_service: предмет %s/%s не найден в каталоге — награда НЕ выдана. "
            "Для титула добавь в TITLE_SEED, для карточки — через /add_card.",
            item_type, item_code,
        )
        return None
    granted = item_service.grant_item(db, user_id, item_type, item_code)
    if granted is None:
        return None  # уже было выдано раньше
    return {
        "code": item_code, "name": info.name, "description": info.description,
        "file_id": info.image_file_id,
    }


def build_context(user: User, hard_quests_completed: int) -> reward_rules.RewardContext:
    """
    `hard_quests_completed` считается вызывающей стороной (quest_service),
    т.к. это агрегат по таблице Quest, а не поле User — не дублируем счётчик.
    """
    return reward_rules.RewardContext(
        quests_done=user.quests_done,
        current_streak=user.current_streak,
        hard_quests_completed=hard_quests_completed,
        reputation=user.reputation,
        level=user.level,
    )


def check_quest_rewards(
    db: Session, user: User, context: reward_rules.RewardContext,
) -> dict:
    """Вызывать после complete_quest + add_reputation_and_xp + update_streak. Возвращает {"titles": [...], "cards": [...]}."""
    new_titles, new_cards = [], []
    for rule in reward_rules.matching_rules(context, reward_rules.QUEST_COMPLETION_RULES):
        granted = _safe_grant(db, user.id, rule.item_type, rule.item_code)
        if granted is None:
            continue
        (new_titles if rule.item_type == ItemType.TITLE else new_cards).append(granted)
    return {"titles": new_titles, "cards": new_cards}


def check_achievements(db: Session, user: User, context: reward_rules.RewardContext) -> list[str]:
    granted_codes = []
    for rule in reward_rules.matching_rules(context, reward_rules.ACHIEVEMENT_RULES):
        result = achievement_service.grant_achievement(db, user.id, rule.item_code)
        if result is not None:
            granted_codes.append(rule.item_code)
    return granted_codes


def check_referral_rewards(db: Session, referrer_id: int, confirmed_referrals: int) -> list[dict]:
    """
    Титулы за вербовку (см. domain/rewards.REFERRAL_RULES,
    balance.REFERRAL_MILESTONES). Вызывается НЕ в момент действия самого
    реферера, а в момент, когда ПРИГЛАШЁННЫЙ им пользователь выполняет свой
    первый квест — см. quest_service.py::complete_quest_and_reward и
    user_service.count_confirmed_referrals. Остальные поля RewardContext
    здесь неважны (REFERRAL_RULES смотрит только на confirmed_referrals),
    заполнены нулями намеренно.
    """
    context = reward_rules.RewardContext(
        quests_done=0, current_streak=0, hard_quests_completed=0, reputation=0, level=1,
        confirmed_referrals=confirmed_referrals,
    )
    new_titles = []
    for rule in reward_rules.matching_rules(context, reward_rules.REFERRAL_RULES):
        granted = _safe_grant(db, referrer_id, rule.item_type, rule.item_code)
        if granted is not None:
            new_titles.append(granted)
    return new_titles


def check_leaderboard_rewards(db: Session, guild_id: int) -> list[dict]:
    """Выдаёт карточку top_guild топ-3 гильдии."""
    from app.services import user_service
    leaders = user_service.get_guild_leaderboard(db, guild_id)
    rewarded = []
    for member in leaders[:3]:
        granted = _safe_grant(db, member.id, ItemType.CARD, reward_rules.LEADERBOARD_TOP3_ITEM.item_code)
        if granted is None:
            continue
        rewarded.append({
            "user_id": member.id, "telegram_user_id": member.telegram_user_id,
            "language_code": member.language_code, "name": granted["name"], "file_id": granted["file_id"],
        })
    return rewarded


def check_early_bird(db: Session, user_id: int, member_count_in_guild: int) -> bool:
    """Выдаёт титул early_bird первым N участникам гильдии (см. reward_rules.EARLY_BIRD_MEMBER_LIMIT)."""
    if member_count_in_guild > reward_rules.EARLY_BIRD_MEMBER_LIMIT:
        return False
    rule = reward_rules.EARLY_BIRD_RULE
    return _safe_grant(db, user_id, rule.item_type, rule.item_code) is not None


def grant_premium_card(db: Session, user_id: int) -> dict | None:
    """Выдаётся отдельно из donate-флоу (не через rule engine — привязано к покупке, не к прогрессу)."""
    return _safe_grant(db, user_id, ItemType.CARD, "premium")
