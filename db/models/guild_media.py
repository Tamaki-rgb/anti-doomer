from datetime import datetime
from sqlalchemy import BigInteger, String, DateTime, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class GuildMedia(Base):
    """Кастомные GIF гильдии."""
    __tablename__ = "guild_media"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    guild_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("guilds.id"), nullable=False)
    # success / fail / support
    media_type: Mapped[str] = mapped_column(String(20), nullable=False)
    # file_id от Telegram — постоянный идентификатор файла
    file_id: Mapped[str] = mapped_column(String(255), nullable=False)
    # Оригинальное имя файла для отображения
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    uploaded_by: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("guild_id", "file_id", name="uq_guild_media"),
    )

    guild    = relationship("Guild")
    uploader = relationship("User")
