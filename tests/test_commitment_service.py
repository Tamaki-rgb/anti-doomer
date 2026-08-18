from datetime import date, timedelta
from types import SimpleNamespace

from app.bot.handlers import commitments as commitments_handlers
from app.bot.scheduler.deadline_checker import _release_advisory_lock, _try_advisory_lock, get_scheduler_timezone
from app.domain import balance
from app.domain.enums import CommitmentLogStatus
from app.services import commitment_service, user_service


def _make_user(db):
    return user_service.create_user(db, telegram_user_id=1, hero_name="Герой", motivation="m", main_goal="g")


def test_advisory_lock_guard_is_noop_on_sqlite(db):
    assert _try_advisory_lock(db, "commitment_midnight_sweep") is True
    assert _release_advisory_lock(db, "commitment_midnight_sweep") is None


def test_create_commitment_respects_limit(db):
    user = _make_user(db)
    for _ in range(balance.COMMITMENT_LIMIT_PER_USER):
        assert commitment_service.create_commitment(db, user.id, "Что-то") is not None
    assert commitment_service.create_commitment(db, user.id, "Ещё одно") is None
    assert commitment_service.count_active(db, user.id) == balance.COMMITMENT_LIMIT_PER_USER


def test_delete_is_soft_and_frees_up_limit_slot(db):
    user = _make_user(db)
    c1 = commitment_service.create_commitment(db, user.id, "Английский")
    commitment_service.create_commitment(db, user.id, "Спорт")
    assert commitment_service.create_commitment(db, user.id, "Третье") is None

    commitment_service.delete_commitment(db, c1)
    assert commitment_service.count_active(db, user.id) == 1
    assert commitment_service.create_commitment(db, user.id, "Третье") is not None


def test_answer_yes_increments_streak_and_times_completed(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    log = commitment_service.create_pending_log(db, commitment.id)

    commitment_service.answer_yes(db, commitment, log)

    assert commitment.current_streak == 1
    assert commitment.best_streak == 1
    assert commitment.times_completed == 1
    assert log.status == CommitmentLogStatus.YES.value


def test_answer_no_resets_streak_without_touching_times_completed(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    commitment.current_streak = 5
    commitment.times_completed = 5
    log = commitment_service.create_pending_log(db, commitment.id)

    commitment_service.answer_no(db, commitment, log)

    assert commitment.current_streak == 0
    assert commitment.times_completed == 5  # не трогаем счётчик выполнений
    assert log.status == CommitmentLogStatus.NO.value


def test_create_pending_log_is_idempotent_per_day(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    first = commitment_service.create_pending_log(db, commitment.id)
    second = commitment_service.create_pending_log(db, commitment.id)
    assert first is not None
    assert second is None  # уже есть лог на сегодня


def test_sweep_expired_pending_resets_streak_silently(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    commitment.current_streak = 10
    yesterday = date.today() - timedelta(days=1)
    commitment_service.create_pending_log(db, commitment.id, today=yesterday)

    affected = commitment_service.sweep_expired_pending(db)

    assert commitment in affected
    assert commitment.current_streak == 0
    log = commitment_service.get_today_log(db, commitment.id, today=yesterday)
    assert log.status == CommitmentLogStatus.NO.value


def test_sweep_does_not_touch_todays_pending_log(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    commitment.current_streak = 3
    commitment_service.create_pending_log(db, commitment.id)  # сегодняшний лог

    affected = commitment_service.sweep_expired_pending(db)

    assert affected == []
    assert commitment.current_streak == 3


def test_apply_streak_freezes_protects_streak_and_consumes_token(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    commitment.current_streak = 10
    yesterday = date.today() - timedelta(days=1)
    commitment_service.create_pending_log(db, commitment.id, today=yesterday)
    assert user.streak_freeze_available == 1  # дефолт по миграции

    frozen = commitment_service.apply_streak_freezes(db)

    assert commitment in frozen
    assert commitment.current_streak == 10  # НЕ сброшен
    assert user.streak_freeze_available == 0  # токен потрачен
    log = commitment_service.get_today_log(db, commitment.id, today=yesterday)
    assert log.status == CommitmentLogStatus.NO.value  # честно: ответа не было

    # После заморозки sweep_expired_pending этот лог уже не видит (не PENDING).
    affected = commitment_service.sweep_expired_pending(db)
    assert affected == []
    assert commitment.current_streak == 10


def test_apply_streak_freezes_does_nothing_without_available_freeze(db):
    user = _make_user(db)
    user.streak_freeze_available = 0
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    commitment.current_streak = 5
    yesterday = date.today() - timedelta(days=1)
    commitment_service.create_pending_log(db, commitment.id, today=yesterday)

    frozen = commitment_service.apply_streak_freezes(db)

    assert frozen == []
    assert commitment.current_streak == 5  # ещё не сброшен — это сделает sweep_expired_pending
    affected = commitment_service.sweep_expired_pending(db)
    assert commitment in affected
    assert commitment.current_streak == 0


def test_apply_streak_freezes_not_wasted_on_zero_streak(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    commitment.current_streak = 0
    yesterday = date.today() - timedelta(days=1)
    commitment_service.create_pending_log(db, commitment.id, today=yesterday)

    frozen = commitment_service.apply_streak_freezes(db)

    assert frozen == []
    assert user.streak_freeze_available == 1  # токен не потрачен впустую


def test_apply_streak_freezes_only_protects_one_commitment_per_user(db):
    user = _make_user(db)
    older = commitment_service.create_commitment(db, user.id, "Раньше созданное")
    newer = commitment_service.create_commitment(db, user.id, "Позже созданное")
    older.current_streak = 3
    newer.current_streak = 7
    yesterday = date.today() - timedelta(days=1)
    commitment_service.create_pending_log(db, older.id, today=yesterday)
    commitment_service.create_pending_log(db, newer.id, today=yesterday)

    frozen = commitment_service.apply_streak_freezes(db)

    assert frozen == [older]  # раньше созданное — защищено единственным токеном
    assert older.current_streak == 3
    assert user.streak_freeze_available == 0

    affected = commitment_service.sweep_expired_pending(db)
    assert affected == [newer]  # на второе токена уже не хватило — сбрасывается как обычно
    assert newer.current_streak == 0


def test_stats_percentage_capped_at_100(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Английский")
    commitment.times_completed = 999  # больше, чем дней с создания

    stats = commitment_service.get_stats(db, commitment)

    assert stats["percentage"] == 100


def test_get_snoozed_pending_today_finds_only_snoozed_unanswered_commitments(db):
    user = _make_user(db)
    snoozed = commitment_service.create_commitment(db, user.id, "Отложенное")
    answered = commitment_service.create_commitment(db, user.id, "Отвеченное")

    snoozed_log = commitment_service.create_pending_log(db, snoozed.id)
    commitment_service.mark_snoozed(db, snoozed_log)

    answered_log = commitment_service.create_pending_log(db, answered.id)
    commitment_service.answer_yes(db, answered, answered_log)

    result = commitment_service.get_snoozed_pending_today(db)

    assert result == [snoozed]


def test_get_snoozed_pending_today_ignores_deleted_commitments(db):
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Удалённое")
    log = commitment_service.create_pending_log(db, commitment.id)
    commitment_service.mark_snoozed(db, log)
    commitment_service.delete_commitment(db, commitment)

    assert commitment_service.get_snoozed_pending_today(db) == []


def test_snooze_reminder_not_resent_after_being_marked_sent(db):
    """
    Найденный баг: recover_snoozed_reminders находила один и тот же
    отложенный лог заново при КАЖДОМ рестарте бота — несколько рестартов
    подряд (например, во время накатки патчей) давали несколько
    дублирующихся сообщений одному пользователю. Симулируем "два рестарта".
    """
    user = _make_user(db)
    commitment = commitment_service.create_commitment(db, user.id, "Спорт")
    log = commitment_service.create_pending_log(db, commitment.id)
    commitment_service.mark_snoozed(db, log)
    db.flush()

    # "Рестарт №1" — recovery находит лог и (как и реальный код) сразу отмечает отправленным.
    first_pass = commitment_service.get_snoozed_pending_today(db)
    assert commitment in first_pass
    commitment_service.mark_snooze_reminder_sent(db, log)
    db.flush()

    # "Рестарт №2" (бот перезапустился ещё раз до ответа пользователя) —
    # напоминание уже отправлено, повторно находить/слать его нельзя.
    second_pass = commitment_service.get_snoozed_pending_today(db)
    assert second_pass == []


def test_snooze_reminder_schedules_in_scheduler_timezone():
    """Откладывание должно идти в таймзоне планировщика, а не в локальном времени процесса."""
    tz = get_scheduler_timezone()

    class FakeScheduler:
        def __init__(self):
            self.calls = []

        def add_job(self, func, trigger, run_date=None, args=None, id=None):
            self.calls.append({"func": func, "trigger": trigger, "run_date": run_date, "args": args, "id": id})

    scheduler = FakeScheduler()
    context = SimpleNamespace(application=SimpleNamespace(bot_data={"scheduler": scheduler}))

    commitments_handlers._schedule_snooze_reminder(context, 42, 1)

    assert scheduler.calls
    run_date = scheduler.calls[0]["run_date"]
    assert run_date.tzinfo is not None
    assert run_date.tzinfo == tz
    assert run_date > __import__("datetime").datetime.now(tz)
