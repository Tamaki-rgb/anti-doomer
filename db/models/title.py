from datetime import datetime
from sqlalchemy import (
    BigInteger,
    String,
    DateTime,
    ForeignKey,
    func,
    UniqueConstraint,
    Text,
    Boolean,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class TitleCatalog(Base):
    __tablename__ = "title_catalog"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    name: Mapped[str] = mapped_column(String(100), nullable=False)

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )


class UserTitle(Base):
    __tablename__ = "user_titles"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
    )

    title_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    granted_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "title_code",
            name="uq_user_title",
        ),
    )

    user = relationship(
        "User",
        back_populates="owned_titles",
    )