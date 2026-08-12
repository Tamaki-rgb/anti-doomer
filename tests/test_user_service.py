from app.services import user_service


def test_add_reputation_only_does_not_touch_xp_or_quests_done(db):
    user = user_service.create_user(db, telegram_user_id=1, hero_name="H", motivation="m", main_goal="g")
    xp_before, quests_before, level_before = user.xp, user.quests_done, user.level

    user_service.add_reputation_only(db, user, 5)

    assert user.reputation == 5
    assert user.xp == xp_before
    assert user.quests_done == quests_before
    assert user.level == level_before


def test_add_reputation_and_xp_still_increments_quests_done_as_before(db):
    """Регрессия: add_reputation_only — новая ОТДЕЛЬНАЯ функция, старое поведение add_reputation_and_xp не поменялось."""
    user = user_service.create_user(db, telegram_user_id=1, hero_name="H", motivation="m", main_goal="g")

    user_service.add_reputation_and_xp(db, user, 10, 15)

    assert user.reputation == 10
    assert user.xp == 15
    assert user.quests_done == 1


def test_grant_streak_freeze_adds_to_existing_balance(db):
    user = user_service.create_user(db, telegram_user_id=1, hero_name="H", motivation="m", main_goal="g")
    assert user.streak_freeze_available == 1  # дефолт

    user_service.grant_streak_freeze(db, user, count=2)

    assert user.streak_freeze_available == 3


def test_get_global_leaderboard_orders_by_requested_metric(db):
    a = user_service.create_user(db, telegram_user_id=1, hero_name="A", motivation="m", main_goal="g")
    b = user_service.create_user(db, telegram_user_id=2, hero_name="B", motivation="m", main_goal="g")
    a.reputation, a.xp = 100, 10
    b.reputation, b.xp = 10, 100
    db.flush()

    by_rep = user_service.get_global_leaderboard(db, order_by="reputation", limit=10)
    by_xp = user_service.get_global_leaderboard(db, order_by="xp", limit=10)

    assert [u.id for u in by_rep] == [a.id, b.id]
    assert [u.id for u in by_xp] == [b.id, a.id]


def test_get_guild_rank_none_when_no_active_guild(db):
    user = user_service.create_user(db, telegram_user_id=1, hero_name="A", motivation="m", main_goal="g")
    assert user_service.get_guild_rank(db, user) is None


def test_referral_link_creates_referred_by_relationship(db):
    referrer = user_service.create_user(db, telegram_user_id=1, hero_name="Referrer", motivation="m", main_goal="g")
    invitee = user_service.create_user(
        db, telegram_user_id=2, hero_name="Invitee", motivation="m", main_goal="g",
        referred_by_user_id=referrer.id,
    )
    assert invitee.referred_by_user_id == referrer.id


def test_count_confirmed_referrals_requires_at_least_one_quest(db):
    referrer = user_service.create_user(db, telegram_user_id=1, hero_name="Referrer", motivation="m", main_goal="g")
    confirmed = user_service.create_user(
        db, telegram_user_id=2, hero_name="Confirmed", motivation="m", main_goal="g",
        referred_by_user_id=referrer.id,
    )
    pending = user_service.create_user(
        db, telegram_user_id=3, hero_name="Pending", motivation="m", main_goal="g",
        referred_by_user_id=referrer.id,
    )
    confirmed.quests_done = 1
    db.flush()

    assert user_service.count_confirmed_referrals(db, referrer.id) == 1
    referral_list = user_service.get_referral_list(db, referrer.id)
    assert {u.id for u in referral_list} == {confirmed.id, pending.id}  # список включает и неподтверждённых
