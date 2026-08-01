from datetime import date, datetime, timedelta

from app.services import commitment_service, quest_service, stats_service, user_service


def _make_user(db, tg_id: int, created_at: datetime | None = None):
    user = user_service.create_user(db, telegram_user_id=tg_id, hero_name=f"Hero{tg_id}", motivation="m", main_goal="g")
    if created_at is not None:
        user.created_at = created_at
        db.flush()  # сессия с autoflush=False (см. app/db/session.py) — иначе аналитика ниже не увидит правку
    return user


def test_growth_and_retention_counts_new_users_by_window(db):
    now = datetime.now()
    _make_user(db, 1, created_at=now - timedelta(hours=2))       # 24ч
    _make_user(db, 2, created_at=now - timedelta(days=3))        # 7д, но не 24ч
    _make_user(db, 3, created_at=now - timedelta(days=20))       # 30д, но не 7д
    _make_user(db, 4, created_at=now - timedelta(days=60))       # старше 30д

    result = stats_service.get_growth_and_retention(db, now=now)

    assert result["new_users_24h"] == 1
    assert result["new_users_7d"] == 2
    assert result["new_users_30d"] == 3


def test_growth_and_retention_counts_quest_creation_as_activity(db):
    now = datetime.now()
    user = _make_user(db, 1, created_at=now - timedelta(days=10))
    quest_service.create_quest(db, user.id, None, "Что-то сделать", "easy", deadline=now + timedelta(days=1))

    result = stats_service.get_growth_and_retention(db, now=now)

    assert result["active_users_24h"] == 1
    assert result["active_users_7d"] == 1


def test_growth_and_retention_counts_manual_commitment_answer_as_activity_but_not_sweep(db):
    now = datetime.now()
    user = _make_user(db, 1, created_at=now - timedelta(days=10))
    commitment = commitment_service.create_commitment(db, user.id, "Спорт")
    log = commitment_service.create_pending_log(db, commitment.id, today=date.today())
    commitment_service.answer_yes(db, commitment, log)
    db.flush()

    result = stats_service.get_growth_and_retention(db, now=now)
    assert result["active_users_7d"] == 1

    # А обязательство, автоматически сброшенное sweep-джобой (не отвечено
    # пользователем), активностью считаться не должно.
    other_user = _make_user(db, 2, created_at=now - timedelta(days=10))
    other_commitment = commitment_service.create_commitment(db, other_user.id, "Английский")
    yesterday = date.today() - timedelta(days=1)
    commitment_service.create_pending_log(db, other_commitment.id, today=yesterday)
    commitment_service.sweep_expired_pending(db)

    result2 = stats_service.get_growth_and_retention(db, now=now)
    assert result2["active_users_7d"] == 1  # только тот, кто реально ответил


def test_retention_d7_is_none_without_old_enough_cohort(db):
    now = datetime.now()
    _make_user(db, 1, created_at=now - timedelta(days=1))  # моложе 7 дней

    result = stats_service.get_growth_and_retention(db, now=now)

    assert result["retention_d7"] is None


def test_retention_d7_percentage_for_old_cohort(db):
    now = datetime.now()
    active_old_user = _make_user(db, 1, created_at=now - timedelta(days=10))
    quest_service.create_quest(db, active_old_user.id, None, "Дело", "easy", deadline=now + timedelta(days=1))
    _make_user(db, 2, created_at=now - timedelta(days=10))  # без активности за 7д

    result = stats_service.get_growth_and_retention(db, now=now)

    assert result["old_users_cohort_7d"] == 2
    assert result["retention_d7"] == 50


def test_growth_and_retention_reports_streak_freeze_counters(db):
    now = datetime.now()
    user = _make_user(db, 1, created_at=now - timedelta(days=10))

    result = stats_service.get_growth_and_retention(db, now=now)
    assert result["freezes_available_total"] == 1
    assert result["users_freeze_used"] == 0

    user.streak_freeze_available = 0
    db.flush()
    result2 = stats_service.get_growth_and_retention(db, now=now)
    assert result2["freezes_available_total"] == 0
    assert result2["users_freeze_used"] == 1
