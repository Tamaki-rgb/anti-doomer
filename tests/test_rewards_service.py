from app.services import rewards_service, user_service


def test_check_referral_rewards_grants_title_once_seeded(db):
    rewards_service.seed_default_titles(db)  # как при старте бота
    referrer = user_service.create_user(db, telegram_user_id=1, hero_name="Referrer", motivation="m", main_goal="g")

    granted = rewards_service.check_referral_rewards(db, referrer.id, confirmed_referrals=1)

    assert len(granted) == 1
    assert granted[0]["code"] == "referral_bard"


def test_check_referral_rewards_is_idempotent(db):
    rewards_service.seed_default_titles(db)
    referrer = user_service.create_user(db, telegram_user_id=1, hero_name="Referrer", motivation="m", main_goal="g")

    first = rewards_service.check_referral_rewards(db, referrer.id, confirmed_referrals=1)
    second = rewards_service.check_referral_rewards(db, referrer.id, confirmed_referrals=1)

    assert len(first) == 1
    assert second == []  # уже выдано — повторно не выдаём


def test_check_referral_rewards_without_seeding_grants_nothing(db):
    """Без seed_default_titles код есть только в правилах, но не в каталоге — награда не выдаётся."""
    referrer = user_service.create_user(db, telegram_user_id=1, hero_name="Referrer", motivation="m", main_goal="g")

    granted = rewards_service.check_referral_rewards(db, referrer.id, confirmed_referrals=1)

    assert granted == []


def test_check_referral_rewards_multiple_milestones_at_once(db):
    rewards_service.seed_default_titles(db)
    referrer = user_service.create_user(db, telegram_user_id=1, hero_name="Referrer", motivation="m", main_goal="g")

    granted = rewards_service.check_referral_rewards(db, referrer.id, confirmed_referrals=5)

    codes = {g["code"] for g in granted}
    assert codes == {"referral_bard", "referral_procrastination_boss"}  # оба порога достигнуты разом
