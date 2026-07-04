from datetime import datetime
from sqlalchemy import BigInteger, String, DateTime, ForeignKey, func, UniqueConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class CardCatalog(Base):
    """Каталог всех существующих карточек (управляется через SQL вручную)."""
    __tablename__ = "card_catalog"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    # file_id Telegram-картинки которую загрузили один раз и переиспользуют
    image_file_id: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class UserCard(Base):
    """Карточки которыми владеет пользователь."""
    __tablename__ = "user_cards"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    card_code: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=False, nullable=False)
    granted_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "card_code", name="uq_user_card"),
    )

    user = relationship("User", back_populates="owned_cards")
