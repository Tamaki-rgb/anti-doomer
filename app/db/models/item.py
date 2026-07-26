from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.domain.enums import ItemType


class ItemCatalog(Base):
    """
    Единый каталог коллекционных предметов: титулы, карточки и (в будущем)
    питомцы/снаряжение/сезонные награды — всё одной таблицей вместо
    отдельных TitleCatalog/CardCatalog, как было в оригинале.

    `image_file_id` нужен только карточкам/питомцам (у титулов — пусто).
    `effects` — JSON-заготовка под будущие бонусы снаряжения/питомцев,
    см. app/domain/effects.py. Сейчас для всех существующих предметов
    (title/card) это всегда `{}` — они чисто косметические, как и в оригинале.
    """

    __tablename__ = "item_catalog"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer(), "sqlite"), primary_key=True, autoincrement=True)
    item_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_file_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    effects: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("item_type", "code", name="uq_item_catalog_type_code"),
    )


class UserItem(Base):
    """
    Владение пользователем предметом любого типа.

    `is_active` — предмет выбран для отображения (профиль/лидерборд) —
    ровно то же значение, что раньше было у Title/Card по отдельности.

    `is_equipped` — отдельный от `is_active` флаг для будущего снаряжения:
    "надето и даёт бонус" — не то же самое, что "показывается в профиле".
    Для существующих title/card он не используется (эффектов у них нет),
    зарезервирован под equipment/pet.
    """

    __tablename__ = "user_items"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer(), "sqlite"), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    item_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    item_code: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_equipped: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    granted_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "item_type", "item_code", name="uq_user_item"),
    )

    user = relationship("User", back_populates="items")
