from __future__ import annotations

from datetime import date as date_
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.domain.enums import CommitmentLogStatus


class CommitmentLog(Base):
    """
    Один чек-ин обязательства за один день. Создаётся планировщиком в момент
    вопроса (19:00) со статусом PENDING; переходит в YES/NO по ответу
    пользователя, либо переводится в NO полуночным sweep-джобом, если
    пользователь не ответил вовсе — с уведомлением в личку (см.
    commitment_service.sweep_expired_pending и
    scheduler/deadline_checker.py::commitment_midnight_sweep).

    Уникальность (commitment_id, log_date) — гарантия того, что за день
    создаётся и обрабатывается ровно один чек-ин, даже если планировщик
    почему-то сработает дважды.
    """

    __tablename__ = "commitment_logs"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer(), "sqlite"), primary_key=True, autoincrement=True)
    commitment_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("commitments.id"), nullable=False)
    log_date: Mapped[date_] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(10), default=CommitmentLogStatus.PENDING.value, nullable=False)
    snoozed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # НАЙДЕННЫЙ БАГ: без этого флага recover_snoozed_reminders (см.
    # deadline_checker.py) слала повторное напоминание НА КАЖДОМ старте бота,
    # если лог всё ещё был "отложен и не отвечен" — несколько рестартов
    # подряд давали несколько дублирующихся сообщений одному пользователю.
    # Теперь напоминание после снуза шлётся ровно один раз, независимо от
    # того, сколько раз бот успел перезапуститься за этот час.
    snooze_reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    answered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    __table_args__ = (UniqueConstraint("commitment_id", "log_date", name="uq_commitment_log_day"),)

    commitment = relationship("Commitment", back_populates="logs")
