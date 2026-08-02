"""
Сервис единого инвентаря предметов (титулы, карточки, в будущем —
питомцы/снаряжение). Заменяет оригинальный `title_service.py`, который
дублировал один и тот же код отдельно для Title и отдельно для Card.

Все функции принимают `item_type` (см. app/domain/enums.ItemType) как обычный
параметр — поведение для title/card/pet/equipment одинаковое, разница только
в данных каталога. Это и есть точка расширения: добавление питомцев не
требует новых функций здесь, только новых записей ItemCatalog с
item_type="pet" и вызовов этих же функций с этим типом.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.item import ItemCatalog, UserItem


def get_catalog(db: Session, item_type: str) -> list[ItemCatalog]:
    return list(
        db.scalars(
            select(ItemCatalog)
            .where(ItemCatalog.item_type == str(item_type))
            .order_by(ItemCatalog.created_at.desc())
        )
    )


def get_item_info(db: Session, item_type: str, code: str) -> ItemCatalog | None:
    return db.scalar(
        select(ItemCatalog).where(
            ItemCatalog.item_type == str(item_type), ItemCatalog.code == code,
        )
    )


def add_to_catalog(
    db: Session, item_type: str, code: str, name: str,
    image_file_id: str | None = None, description: str | None = None,
    effects: dict | None = None,
) -> ItemCatalog:
    item = ItemCatalog(
        item_type=str(item_type), code=code, name=name,
        image_file_id=image_file_id, description=description,
        effects=effects or {},
    )
    db.add(item)
    db.flush()
    return item


def grant_item(db: Session, user_id: int, item_type: str, item_code: str) -> UserItem | None:
    """Выдаёт предмет пользователю. Возвращает None, если уже выдан (идемпотентно)."""
    existing = db.scalar(
        select(UserItem).where(
            UserItem.user_id == user_id,
            UserItem.item_type == str(item_type),
            UserItem.item_code == item_code,
        )
    )
    if existing:
        return None
    owned = UserItem(user_id=user_id, item_type=str(item_type), item_code=item_code)
    db.add(owned)
    db.flush()
    return owned


def revoke_item(db: Session, user_id: int, item_type: str, item_code: str) -> bool:
    """
    Отзывает предмет (например, карточку "premium" при истечении Premium —
    см. user_service.revoke_personal_premium). Если предмет был активным
    (is_active) — просто удаляется вместе с флагом, ничего не выбирается
    взамен автоматически (пользователь выберет другую активную карточку сам,
    см. /my_cards). Возвращает False, если предмета и так не было —
    вызывающая сторона может звать это безусловно, идемпотентно.
    """
    item = db.scalar(
        select(UserItem).where(
            UserItem.user_id == user_id,
            UserItem.item_type == str(item_type),
            UserItem.item_code == item_code,
        )
    )
    if not item:
        return False
    db.delete(item)
    return True


def get_user_items(db: Session, user_id: int, item_type: str) -> list[UserItem]:
    return list(
        db.scalars(
            select(UserItem).where(
                UserItem.user_id == user_id, UserItem.item_type == str(item_type),
            )
        )
    )


def get_active_item(db: Session, user_id: int, item_type: str) -> UserItem | None:
    return db.scalar(
        select(UserItem).where(
            UserItem.user_id == user_id,
            UserItem.item_type == str(item_type),
            UserItem.is_active.is_(True),
        )
    )


def set_active_item(db: Session, user_id: int, item_type: str, item_code: str) -> bool:
    """Делает один предмет данного типа активным (для отображения), снимая активность с остальных того же типа."""
    owned_items = get_user_items(db, user_id, item_type)
    target = next((i for i in owned_items if i.item_code == item_code), None)
    if not target:
        return False
    for item in owned_items:
        item.is_active = item.item_code == item_code
    return True


def get_equipped_items(db: Session, user_id: int) -> list[UserItem]:
    """Экипированные предметы (снаряжение/питомцы) — для домена эффектов. Сейчас всегда пусто, is_equipped ещё нигде не выставляется."""
    return list(
        db.scalars(
            select(UserItem).where(UserItem.user_id == user_id, UserItem.is_equipped.is_(True))
        )
    )


def get_equipped_effects(db: Session, user_id: int) -> list[dict]:
    """
    Список `effects`-словарей из каталога для всех экипированных предметов
    пользователя. Передаётся в `app/domain/effects.compute_reward_modifiers()`.
    Сейчас всегда возвращает [] — нет экипируемых предметов с эффектами.
    """
    equipped = get_equipped_items(db, user_id)
    if not equipped:
        return []
    result = []
    for ui in equipped:
        info = get_item_info(db, ui.item_type, ui.item_code)
        if info and info.effects:
            result.append(info.effects)
    return result
