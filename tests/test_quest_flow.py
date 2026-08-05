from datetime import datetime, timedelta

from app.domain.enums import ItemType, QuestStatus
from app.services import guild_service, item_service, quest_service, rewards_service, user_service


def _make_guild_with_members(db, n_voters=2):
    author = user_service.create_user(db, telegram_user_id=1, hero_name="Автор", motivation="m", main_goal="g")
    guild = guild_service.create_guild(db, telegram_chat_id=100, title="Гильдия")
    user_service.join_guild(db, author, guild)
    voters = []
    for i in range(n_voters):
        v = user_service.create_user(db, telegram_user_id=10 + i, hero_name=f"Голос{i}", motivation="m", main_goal="g")
        user_service.join_guild(db, v, guild)
        voters.append(v)
    return author, guild, voters


def test_quest_completion_updates_reputation_xp_and_status(db):
    author, guild, voters = _make_guild_with_members(db)
    quest = quest_service.create_quest(db, author.id, guild.id, "Квест", "easy", datetime.now() + timedelta(days=1))
    quest_service.submit_for_review(db, quest, "text", "готово")

    votes_needed = quest_service.get_votes_needed(db, guild.id, quest.difficulty)
    for v in voters[:votes_needed]:
        quest_service.add_vote(db, quest.id, v.id, True)
    yes, _ = quest_service.count_votes(db, quest.id)
    assert yes >= votes_needed

    result = quest_service.complete_quest_and_reward(db, quest, author, guild)

    assert quest.status == QuestStatus.COMPLETED.value
    assert author.reputation == 10  # easy reward, без эффектов
    assert author.xp == 15
    assert author.quests_done == 1
    assert result.new_streak == 1


def test_quest_rejection_increments_failed_and_resets_win_streak(db):
    author, guild, voters = _make_guild_with_members(db)
    guild.win_streak = 3
    quest = quest_service.create_quest(db, author.id, guild.id, "Квест", "easy", datetime.now() + timedelta(days=1))
    quest_service.submit_for_review(db, quest, "text", "готово")

    votes_needed = quest_service.get_votes_needed(db, guild.id, quest.difficulty)
    for v in voters[:votes_needed]:
        quest_service.add_vote(db, quest.id, v.id, False)

    quest_service.reject_quest(db, quest, author, guild)

    assert quest.status == QuestStatus.FAILED.value
    assert author.quests_failed == 1
    assert author.current_streak == 0  # не менялся — отклонение не трогает стрик


def test_first_quest_of_referred_user_grants_referrer_title(db):
    rewards_service.seed_default_titles(db)
    referrer, guild, voters = _make_guild_with_members(db)

    invitee = user_service.create_user(
        db, telegram_user_id=99, hero_name="Приглашённый", motivation="m", main_goal="g",
        referred_by_user_id=referrer.id,
    )
    user_service.join_guild(db, invitee, guild)

    quest = quest_service.create_quest(db, invitee.id, guild.id, "Первый квест", "easy", datetime.now() + timedelta(days=1))
    quest_service.submit_for_review(db, quest, "text", "готово")
    votes_needed = quest_service.get_votes_needed(db, guild.id, quest.difficulty)
    for v in voters[:votes_needed]:
        quest_service.add_vote(db, quest.id, v.id, True)

    result = quest_service.complete_quest_and_reward(db, quest, invitee, guild)

    assert invitee.quests_done == 1
    assert len(result.referrer_new_titles) == 1
    assert result.referrer_new_titles[0]["code"] == "referral_bard"
    assert result.referrer_telegram_id == referrer.telegram_user_id


def test_second_quest_of_referred_user_does_not_regrant_title(db):
    """Титул выдаётся только на ПЕРВОМ квесте приглашённого — на втором quests_done уже 2, условие == 1 не совпадает повторно (а condition >= 1 уже удовлетворено раньше — идемпотентность через _safe_grant)."""
    rewards_service.seed_default_titles(db)
    referrer, guild, voters = _make_guild_with_members(db)
    invitee = user_service.create_user(
        db, telegram_user_id=99, hero_name="Приглашённый", motivation="m", main_goal="g",
        referred_by_user_id=referrer.id,
    )
    user_service.join_guild(db, invitee, guild)
    votes_needed = quest_service.get_votes_needed(db, guild.id, "easy")

    for _ in range(2):
        quest = quest_service.create_quest(db, invitee.id, guild.id, "Квест", "easy", datetime.now() + timedelta(days=1))
        quest_service.submit_for_review(db, quest, "text", "готово")
        for v in voters[:votes_needed]:
            quest_service.add_vote(db, quest.id, v.id, True)
        result = quest_service.complete_quest_and_reward(db, quest, invitee, guild)

    assert result.referrer_new_titles == []  # на втором квесте уже нечего выдавать заново


def test_deadline_failure_resets_guild_win_streak_but_not_user_streak(db):
    author, guild, _ = _make_guild_with_members(db, n_voters=0)
    author.current_streak = 5
    guild.win_streak = 3
    quest = quest_service.create_quest(db, author.id, guild.id, "Квест", "hard", datetime.now() - timedelta(hours=1))

    quest_service.fail_quest_deadline(db, quest, author, guild)

    assert quest.status == QuestStatus.FAILED.value
    assert guild.win_streak == 0
    assert author.current_streak == 5  # сознательно НЕ сбрасывается, как в оригинале


def test_card_not_in_catalog_is_not_granted_but_does_not_crash(db):
    author, guild, voters = _make_guild_with_members(db)
    quest = quest_service.create_quest(db, author.id, guild.id, "Квест", "easy", datetime.now() + timedelta(days=1))
    quest_service.submit_for_review(db, quest, "text", "готово")
    for v in voters:
        quest_service.add_vote(db, quest.id, v.id, True)

    # Каталог карточек пуст — first_quest_card не должна выдаться, но и упасть тоже не должно
    result = quest_service.complete_quest_and_reward(db, quest, author, guild)
    assert result.new_cards == []
    assert item_service.get_user_items(db, author.id, ItemType.CARD) == []


def test_vote_on_already_completed_quest_is_rejected_no_double_reward(db):
    """
    Найденный баг: без проверки статуса в add_vote, голос НОВОГО voter-а на
    уже COMPLETED квесте всё ещё удовлетворял бы yes_votes >= votes_needed
    и мог привести к повторному вызову complete_quest_and_reward в хендлере
    (двойная выдача XP/репутации/карточек). Здесь проверяем сам сервисный
    барьер: голосовать на уже решённый квест нельзя вообще.
    """
    author, guild, voters = _make_guild_with_members(db, n_voters=3)
    quest = quest_service.create_quest(db, author.id, guild.id, "Квест", "easy", datetime.now() + timedelta(days=1))
    quest_service.submit_for_review(db, quest, "text", "готово")
    votes_needed = quest_service.get_votes_needed(db, guild.id, quest.difficulty)

    for v in voters[:votes_needed]:
        quest_service.add_vote(db, quest.id, v.id, True)
    quest_service.complete_quest_and_reward(db, quest, author, guild)
    xp_after_first_completion = author.xp

    # Ещё один участник (не голосовавший раньше) пытается проголосовать на
    # уже завершённый квест — например, протухшая кнопка или гоночный клик.
    late_voter = voters[votes_needed]
    result = quest_service.add_vote(db, quest.id, late_voter.id, True)

    assert result is None
    assert author.xp == xp_after_first_completion  # награда НЕ задвоилась
