from sqlalchemy import BigInteger, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base


class QuestMember(Base):
    __tablename__ = "quest_members"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    quest_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("quests.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    __table_args__ = (
        UniqueConstraint("quest_id", "user_id", name="uq_quest_member"),
    )

    quest = relationship("Quest", back_populates="members")
    user = relationship("User")
