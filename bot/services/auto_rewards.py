"""
Система автоматической выдачи титулов и карточек.
Проверяется после каждого значимого события.

Коды для каталога (добавлять через /add_title и /add_card):

ТИТУЛЫ:
  streak_champion    — стрик 7 дней
  streak_legend      — стрик 30 дней
  hard_slayer        — 5 сложных квестов
  guild_veteran      — 10 квестов
  centurion          — 100 квестов
  reputation_master  — 500 репутации
  level_max          — 5 уровень
  early_bird         — один из первых 10 в гильдии

КАРТОЧКИ:
  beginning          — первый квест
  premium            — купил Premium
  streak_fire        — стрик 7 дней
  hard_diamond       — первый сложный квест
  veteran_shield     — 10 квестов
  legend_crown       — 25 квестов
  top_guild          — топ-3 гильдии
"""
import logging
from sqlalchemy.orm import Session
from db.models.user import User
from db.models.quest import Quest

logger = logging.getLogger(__name__)

# Титулы не требуют внешних ассетов (только код/название/описание),
# поэтому их можно безопасно засеять автоматически при старте бота.
REQUIRED_TITLES = {
    "streak_champion":   ("Чемпион серии",       "Стрик 7 дней подряд"),
    "streak_legend":     ("Легенда серии",       "Стрик 30 дней подряд"),
    "hard_slayer":       ("Убийца сложных квестов", "5 квестов сложности Hard"),
    "guild_veteran":     ("Ветеран гильдии",     "10 выполненных квестов"),
    "centurion":         ("Центурион",           "100 выполненных квестов"),
    "reputation_master": ("Мастер репутации",    "500 очков репутации"),
    "level_max":         ("Легенда гильдии",     "Достигнут 5 уровень"),
    "early_bird":        ("Ранняя пташка",        "Один из первых 10 в гильдии"),
}

# Карточки требуют реальную картинку (Telegram file_id), поэтому
# автоматически их создать нельзя — только через /add_card с картинкой.
# Список ниже используется только для диагностики (см. /rewards_status).
REQUIRED_CARDS = {
    "beginning":      "Первый квест",
    "premium":        "Покровитель",
    "streak_fire":    "Огонь серии (7 дней)",
    "hard_diamond":   "Алмаз сложности (первый Hard)",
    "veteran_shield": "Щит ветерана (10 квестов)",
    "legend_crown":   "Корона легенды (25 квестов)",
    "top_guild":      "Топ-3 гильдии",
}


def seed_default_titles(db: Session) -> list[str]:
    """
    Добавляет в каталог все титулы из REQUIRED_TITLES, которых там ещё нет.
    Идемпотентно — безопасно вызывать при каждом старте бота.
    Возвращает список кодов, которые были добавлены (для лога).
    """
    from bot.services.title_service import add_title_to_catalog, get_title_info
    added = []
    for code, (name, description) in REQUIRED_TITLES.items():
        if not get_title_info(db, code):
            add_title_to_catalog(db, code, name, description)
            added.append(code)
    return added


def get_missing_reward_codes(db: Session) -> dict:
    """
    Возвращает {"titles": [...], "cards": [...]} — коды наград, которые
    используются в check_quest_rewards(), но отсутствуют в каталоге.
    Пока код отсутствует, соответствующая награда НИКОГДА не будет выдана
    и уведомление о ней не придёт — это НЕ ошибка, а не хватает данных.
    Используется командой /rewards_status в админ-панели.
    """
    from bot.services.title_service import get_title_info, get_card_info
    missing_titles = [c for c in REQUIRED_TITLES if not get_title_info(db, c)]
    missing_cards  = [c for c in REQUIRED_CARDS if not get_card_info(db, c)]
    return {"titles": missing_titles, "cards": missing_cards}


def _safe_grant_title(db: Session, user_id: int, code: str) -> bool:
    from bot.services.title_service import grant_title, get_title_info
    if not get_title_info(db, code):
        logger.warning(
            "auto_rewards: титул с кодом '%s' не найден в каталоге — "
            "награда НЕ выдана. Добавь его через /add_title %s <Название>",
            code, code,
        )
        return False
    return grant_title(db, user_id, code) is not None


def _safe_grant_card(db: Session, user_id: int, code: str) -> str | None:
    from bot.services.title_service import grant_card, get_card_info
    info = get_card_info(db, code)
    if not info:
        logger.warning(
            "auto_rewards: карточка с кодом '%s' не найдена в каталоге — "
            "награда НЕ выдана. Добавь её через /add_card %s <Название> + картинка",
            code, code,
        )
        return None
    result = grant_card(db, user_id, code)
    return info.image_file_id if result is not None else None


def check_quest_rewards(db: Session, user: User, quest: Quest) -> dict:
    """
    Вызывать после complete_quest + add_reputation_and_xp + update_streak.
    Возвращает {"titles": [...], "cards": [...]}.
    """
    from bot.services.title_service import get_title_info, get_card_info

    new_titles = []
    new_cards  = []

    hard_done = db.query(Quest).filter(
        Quest.user_id == user.id,
        Quest.difficulty == "hard",
        Quest.status == "completed",
    ).count()

    checks = [
        # (условие, title_code, card_code)
        (user.quests_done >= 1,     None,               "beginning"),
        (user.current_streak >= 7,  "streak_champion",  "streak_fire"),
        (user.current_streak >= 30, "streak_legend",    None),
        (hard_done >= 1,            None,               "hard_diamond"),
        (hard_done >= 5,            "hard_slayer",      None),
        (user.quests_done >= 10,    "guild_veteran",    "veteran_shield"),
        (user.quests_done >= 25,    None,               "legend_crown"),
        (user.quests_done >= 100,   "centurion",        None),
        (user.reputation >= 500,    "reputation_master", None),
        (user.level >= 5,           "level_max",        None),
    ]

    for condition, title_code, card_code in checks:
        if not condition:
            continue
        if title_code:
            if _safe_grant_title(db, user.id, title_code):
                info = get_title_info(db, title_code)
                if info:
                    new_titles.append({
                        "code": title_code,
                        "name": info.name,
                        "description": info.description,
                    })
        if card_code:
            file_id = _safe_grant_card(db, user.id, card_code)
            if file_id:
                info = get_card_info(db, card_code)
                if info:
                    new_cards.append({
                        "code": card_code,
                        "name": info.name,
                        "description": info.description,
                        "file_id": file_id,
                    })

    return {"titles": new_titles, "cards": new_cards}


def check_leaderboard_rewards(db: Session, guild_id: int) -> list[dict]:
    """Выдаёт карточку top_guild топ-3 гильдии."""
    from bot.services.user_service import get_guild_leaderboard
    from bot.services.title_service import get_card_info
    leaders  = get_guild_leaderboard(db, guild_id)
    rewarded = []
    for member in leaders[:3]:
        file_id = _safe_grant_card(db, member.id, "top_guild")
        if file_id:
            info = get_card_info(db, "top_guild")
            rewarded.append({
                "user_id": member.id,
                "telegram_user_id": member.telegram_user_id,
                "language_code": member.language_code,
                "name": info.name if info else "top_guild",
                "file_id": file_id,
            })
    return rewarded


def check_early_bird(db: Session, user_id: int, guild_id: int) -> bool:
    """Выдаёт титул early_bird первым 10 участникам гильдии."""
    from db.models.membership import Membership
    count = db.query(Membership).filter(Membership.guild_id == guild_id).count()
    if count <= 10:
        return _safe_grant_title(db, user_id, "early_bird")
    return False
