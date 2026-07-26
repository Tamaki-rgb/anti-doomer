"""
Единые перечисления для доменных понятий.

В оригинальном проекте статусы/типы были "магическими строками"
(`"active"`, `"pending_review"`, `"easy"`, ...), разбросанными по хендлерам,
сервисам и даже f-строкам callback_data. Здесь они собраны в одном месте:
опечатка в статусе теперь будет ошибкой уже на этапе разработки (IDE/линтер),
а не тихим "квест не найден" в проде.

Модели и сервисы продолжают хранить значения как обычные строки в БД
(через `str, Enum` — Enum, сериализуемый как str), так что миграция БД
не требуется — меняется только то, как код ссылается на эти значения.
"""
from enum import Enum


class StrEnum(str, Enum):
    """Enum, значения которого ведут себя как обычные str (совместимо с SQLAlchemy String-колонками)."""

    def __str__(self) -> str:
        return str(self.value)


class QuestStatus(StrEnum):
    ACTIVE = "active"
    PENDING_REVIEW = "pending_review"
    COMPLETED = "completed"
    FAILED = "failed"


class QuestDifficulty(StrEnum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestType(StrEnum):
    SOLO = "solo"
    GROUP = "group"


class ProofType(StrEnum):
    PHOTO = "photo"
    VIDEO = "video"
    DOCUMENT = "document"
    TEXT = "text"


class GuildRole(StrEnum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"


class ItemType(StrEnum):
    """
    Тип предмета в едином инвентаре.

    TITLE и CARD — то, что уже есть и работает сегодня.
    PET, EQUIPMENT, SEASON_REWARD — зарезервированные значения под будущие
    фичи. Модель и сервис уже умеют работать с любым ItemType одинаково;
    добавление нового типа не требует новых таблиц/сервисов, только:
      1) новых записей в каталоге (ItemCatalog) с этим item_type,
      2) при необходимости — новых полей в `effects` JSON,
      3) при необходимости — новых RewardRule в domain/rewards.py.
    """
    TITLE = "title"
    CARD = "card"
    PET = "pet"
    EQUIPMENT = "equipment"
    SEASON_REWARD = "season_reward"


class CommitmentLogStatus(StrEnum):
    """
    Статус чек-ина ежедневного обязательства за конкретный день.
    PENDING выставляется в момент вопроса (19:00) и должен смениться на
    YES/NO до полуночи — иначе полуночный sweep (см. commitment_service.py)
    молча переводит его в NO и сбрасывает стрик, без доп. уведомления и
    без "обвинения" пользователя (философия АнтиДумера — честность, не кнут).
    """
    PENDING = "pending"
    YES = "yes"
    NO = "no"


class GuildEventType(StrEnum):
    NEW_QUEST = "new_quest"
    NEW_MEMBER = "new_member"
    QUEST_COMPLETED = "quest_completed"
    QUEST_FAILED = "quest_failed"
    QUEST_REJECTED = "quest_rejected"
    QUEST_PENDING = "quest_pending"
    COMMITMENT_DONE = "commitment_done"
    COMMITMENT_MISSED = "commitment_missed"


class MediaType(StrEnum):
    SUCCESS = "success"
    FAIL = "fail"
    SUPPORT = "support"
    CELEBRATION = "celebration"
