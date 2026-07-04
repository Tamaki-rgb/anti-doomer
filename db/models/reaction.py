from datetime import datetime
from sqlalchemy import BigInteger, String, DateTime, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class Reaction(Base):
    __tablename__ = "reactions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("guild_events.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    reaction_type: Mapped[str] = mapped_column(String(20), nullable=False)  # fire / muscle / laugh
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("event_id", "user_id", "reaction_type", name="uq_reaction"),
    )

    event = relationship("GuildEvent", back_populates="reactions")
    user = relationship("User", back_populates="reactions")
