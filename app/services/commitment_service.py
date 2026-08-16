"""
Сервис ежедневных обязательств (Daily Commitments).

Параллельная квестам система: у каждого обязательства свой стрик и свой
счётчик выполнений, независимый от прогресса пользователя по квестам.
XP от обязательств идёт в тот же общий пул (User.xp/level), но суммы
намеренно меньше квестовых (см. app/domain/balance.COMMITMENT_XP_REWARD) —
это не квест, а ежедневная честность перед собой.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import today_local
from app.db.models.commitment import Commitment
from app.db.models.commitment_log import CommitmentLog
from app.db.models.user import User
from app.domain import balance
from app.domain.enums import CommitmentLogStatus


def count_active(db: Session, user_id: int) -> int:
    return db.scalar(
        select(func.count()).select_from(Commitment).where(
            Commitment.user_id == user_id, Commitment.is_active.is_(True),
        )
    ) or 0


def create_commitment(db: Session, user_id: int, title: str, description: str | None = None) -> Commitment | None:
    """Возвращает None, если у пользователя уже balance.COMMITMENT_LIMIT_PER_USER активных обязательств."""
    if count_active(db, user_id) >= balance.COMMITMENT_LIMIT_PER_USER:
        return None
    commitment = Commitment(user_id=user_id, title=title, description=description)
    db.add(commitment)
    db.flush()
    return commitment


def get_user_commitments(db: Session, user_id: int, active_only: bool = True) -> list[Commitment]:
    stmt = select(Commitment).where(Commitment.user_id == user_id)
    if active_only:
        stmt = stmt.where(Commitment.is_active.is_(True))
    return list(db.scalars(stmt.order_by(Commitment.created_at.asc())))


def get_commitment(db: Session, commitment_id: int) -> Commitment | None:
    return db.get(Commitment, commitment_id)


def delete_commitment(db: Session, commitment: Commitment) -> None:
    """Мягкое удаление — история (CommitmentLog) и статистика сохраняются, просто больше не спрашиваем и не считаем в лимит."""
    commitment.is_active = False
    db.flush()


def get_all_active_commitments_for_checkin(db: Session) -> list[Commitment]:
    """Для планировщика: все активные обязательства всех пользователей (единое время 19:00 для всех, см. balance.py)."""
    return list(db.scalars(select(Commitment).where(Commitment.is_active.is_(True))))


def get_snoozed_pending_today(db: Session, today: date | None = None) -> list[Commitment]:
    """
    Обязательства, у которых сегодняшний чек-ин уже отложен кнопкой "Напомнить
    позже" (log.snoozed=True), ответа так и не последовало (log.status
    всё ещё PENDING), И повторное напоминание ЕЩЁ НЕ ОТПРАВЛЕНО
    (snooze_reminder_sent=False).

    Существует для восстановления после рестарта бота (см.
    scheduler/deadline_checker.py::recover_snoozed_reminders): напоминание
    "через час" ставится как одноразовая джоба apscheduler в памяти процесса
    (app/bot/handlers/commitments.py::_schedule_snooze_reminder) — если бот
    перезапустится до её срабатывания (деплой, падение контейнера), джоба
    теряется безвозвратно и раньше пользователь просто никогда не получал
    обещанное напоминание. В схеме нет отдельного поля с точным временем
    нажатия "Напомнить позже", поэтому при восстановлении вопрос присылается
    сразу при старте бота, а не спустя оставшийся час — это осознанный
    компромисс (лучше раньше срока, чем никогда).

    НАЙДЕННЫЙ БАГ: без фильтра по snooze_reminder_sent эта функция находила
    один и тот же лог заново при КАЖДОМ рестарте бота (пока он оставался
    PENDING) — несколько рестартов подряд давали несколько дублирующихся
    сообщений одному пользователю. Вызывающая сторона обязана вызвать
    mark_snooze_reminder_sent() сразу после того, как нашла лог через эту
    функцию (см. deadline_checker.py::recover_snoozed_reminders).
    """
    today = today or today_local()
    stmt = (
        select(Commitment)
        .join(CommitmentLog, CommitmentLog.commitment_id == Commitment.id)
        .where(
            CommitmentLog.log_date == today,
            CommitmentLog.status == CommitmentLogStatus.PENDING.value,
            CommitmentLog.snoozed.is_(True),
            CommitmentLog.snooze_reminder_sent.is_(False),
            Commitment.is_active.is_(True),
        )
    )
    return list(db.scalars(stmt))


def mark_snooze_reminder_sent(db: Session, log: CommitmentLog) -> CommitmentLog:
    """
    Отмечает, что повторное напоминание после "Напомнить позже" уже
    отправлено — вызывать сразу после успешной (или даже попытанной, см.
    существующий паттерн mark_notified в quest_service) отправки сообщения,
    и из обычного одноразового apscheduler-джоба (commitments.py), и из
    recovery-функции при рестарте (deadline_checker.py) — оба пути должны
    использовать эту функцию, иначе баг с дублями вернётся с другой стороны.
    """
    log.snooze_reminder_sent = True
    return log


# ── Чек-ин за день ────────────────────────────────────────────

def get_today_log(db: Session, commitment_id: int, today: date | None = None) -> CommitmentLog | None:
    today = today or today_local()
    return db.scalar(
        select(CommitmentLog).where(CommitmentLog.commitment_id == commitment_id, CommitmentLog.log_date == today)
    )


def create_pending_log(db: Session, commitment_id: int, today: date | None = None) -> CommitmentLog | None:
    """Создаёт PENDING-лог на сегодня. Возвращает None, если лог на сегодня уже есть (защита от повторного срабатывания джобы)."""
    today = today or today_local()
    if get_today_log(db, commitment_id, today):
        return None
    log = CommitmentLog(commitment_id=commitment_id, log_date=today, status=CommitmentLogStatus.PENDING.value)
    db.add(log)
    db.flush()
    return log


def mark_snoozed(db: Session, log: CommitmentLog) -> CommitmentLog:
    log.snoozed = True
    return log


def answer_yes(db: Session, commitment: Commitment, log: CommitmentLog) -> Commitment:
    log.status = CommitmentLogStatus.YES.value
    log.answered_at = datetime.now()

    commitment.current_streak += 1
    if commitment.current_streak > commitment.best_streak:
        commitment.best_streak = commitment.current_streak
    commitment.times_completed += 1
    return commitment


def answer_no(db: Session, commitment: Commitment, log: CommitmentLog) -> Commitment:
    log.status = CommitmentLogStatus.NO.value
    log.answered_at = datetime.now()
    commitment.current_streak = 0
    return commitment


def apply_streak_freezes(db: Session, today: date | None = None) -> list[Commitment]:
    """
    Вызывается ПЕРЕД sweep_expired_pending (см.
    scheduler/deadline_checker.py::commitment_midnight_sweep) — принципиально
    не трогает саму sweep_expired_pending и её тесты, а обрабатывает
    просроченные PENDING-логи первым проходом.

    Стрик-фриз — один на пользователя суммарно (User.streak_freeze_available),
    а не на каждое обязательство отдельно. Если у пользователя несколько
    обязательств одновременно просрочены за эту ночь — защищается только
    первое (по дате создания обязательства), токен всё равно один. Не имеет
    смысла тратить фриз на обязательство с current_streak == 0 — там нечего
    защищать.

    Лог помечается как NO (честно: ответа не было), но current_streak
    НЕ сбрасывается — в этом и есть защита. После этой функции такой лог уже
    не PENDING, поэтому sweep_expired_pending его больше не увидит и повторно
    не обработает.

    Возвращает список Commitment, чей стрик был защищён (для уведомления —
    см. deadline_checker.py).
    """
    today = today or today_local()
    stale_logs = list(
        db.scalars(
            select(CommitmentLog)
            .join(Commitment, Commitment.id == CommitmentLog.commitment_id)
            .where(CommitmentLog.status == CommitmentLogStatus.PENDING.value, CommitmentLog.log_date < today)
            .order_by(Commitment.created_at.asc())
        )
    )
    frozen = []
    for log in stale_logs:
        commitment = db.get(Commitment, log.commitment_id)
        if not commitment or commitment.current_streak <= 0:
            continue
        user = db.get(User, commitment.user_id)
        if not user or user.streak_freeze_available <= 0:
            continue

        user.streak_freeze_available -= 1
        log.status = CommitmentLogStatus.NO.value
        log.answered_at = datetime.now()
        # commitment.current_streak сознательно не трогаем — защита именно в этом.
        frozen.append(commitment)
    # Сессия создаётся с autoflush=False (см. app/db/session.py) — без явного
    # flush() последующий sweep_expired_pending в той же транзакции увидел бы
    # в БД ещё старый статус PENDING и попытался бы сбросить стрик повторно.
    db.flush()
    return frozen


def sweep_expired_pending(db: Session, today: date | None = None) -> list[Commitment]:
    """
    Полуночный sweep: любой PENDING-лог за вчера (или раньше — на случай, если
    планировщик не работал сутки) переводится в NO, стрик сбрасывается.
    Уведомление пользователю в личку отправляет вызывающая сторона
    (см. scheduler/deadline_checker.py::commitment_midnight_sweep) — сам
    сервис остаётся без знания о Telegram/боте, как и весь app/services.
    Возвращает список задетых Commitment (для логирования/тестов/уведомлений).
    """
    today = today or today_local()
    stale_logs = list(
        db.scalars(
            select(CommitmentLog).where(
                CommitmentLog.status == CommitmentLogStatus.PENDING.value, CommitmentLog.log_date < today,
            )
        )
    )
    affected = []
    for log in stale_logs:
        commitment = db.get(Commitment, log.commitment_id)
        if not commitment:
            continue
        log.status = CommitmentLogStatus.NO.value
        commitment.current_streak = 0
        affected.append(commitment)
    return affected


# ── Статистика ───────────────────────────────────────────────

def get_stats(db: Session, commitment: Commitment) -> dict:
    days_since_created = max((today_local() - commitment.created_at.date()).days, 1)
    percentage = round(commitment.times_completed / days_since_created * 100)
    return {
        "current_streak": commitment.current_streak,
        "best_streak": commitment.best_streak,
        "times_completed": commitment.times_completed,
        "days_since_created": days_since_created,
        "percentage": min(percentage, 100),
    }
