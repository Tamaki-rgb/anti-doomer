from datetime import date, timedelta

from app.domain import balance
from app.domain.enums import CommitmentLogStatus
from app.services import commitment_service, user_service


def _make_user(db):
    return user_service.create_user(db, telegram_user_id=1, hero_name="Герой", motivation="m", main_goal="g")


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
