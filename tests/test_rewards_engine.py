from app.domain import rewards


def test_no_rules_match_fresh_user():
    ctx = rewards.RewardContext(quests_done=0, current_streak=0, hard_quests_completed=0, reputation=0, level=1)
    assert rewards.matching_rules(ctx, rewards.QUEST_COMPLETION_RULES) == []


def test_first_quest_grants_beginning_card():
    ctx = rewards.RewardContext(quests_done=1, current_streak=1, hard_quests_completed=0, reputation=10, level=1)
    matched_codes = {r.code for r in rewards.matching_rules(ctx, rewards.QUEST_COMPLETION_RULES)}
    assert "first_quest_card" in matched_codes


def test_streak_7_grants_both_title_and_card():
    ctx = rewards.RewardContext(quests_done=7, current_streak=7, hard_quests_completed=0, reputation=70, level=1)
    matched_codes = {r.code for r in rewards.matching_rules(ctx, rewards.QUEST_COMPLETION_RULES)}
    assert "streak_7_title" in matched_codes
    assert "streak_7_card" in matched_codes
    assert "streak_30_title" not in matched_codes  # порог ещё не достигнут


def test_level_and_reputation_cards_are_separate_and_gated_correctly():
    low = rewards.RewardContext(quests_done=0, current_streak=0, hard_quests_completed=0, reputation=500, level=9)
    matched_low = {r.item_code for r in rewards.matching_rules(low, rewards.QUEST_COMPLETION_RULES)}
    assert "level_10_card" not in matched_low
    assert "reputation_1000_card" not in matched_low

    level_only = rewards.RewardContext(quests_done=0, current_streak=0, hard_quests_completed=0, reputation=500, level=20)
    matched_level = {r.item_code for r in rewards.matching_rules(level_only, rewards.QUEST_COMPLETION_RULES)}
    assert {"level_10_card", "level_20_card"} <= matched_level
    assert "level_30_card" not in matched_level
    assert "reputation_1000_card" not in matched_level  # уровень не должен триггерить карточку репутации

    reputation_only = rewards.RewardContext(quests_done=0, current_streak=0, hard_quests_completed=0, reputation=3200, level=1)
    matched_rep = {r.item_code for r in rewards.matching_rules(reputation_only, rewards.QUEST_COMPLETION_RULES)}
    assert {"reputation_1000_card", "reputation_3200_card"} <= matched_rep
    assert "reputation_7000_card" not in matched_rep
    assert "level_10_card" not in matched_rep  # репутация не должна триггерить карточку уровня


def test_achievement_rules_scale_with_balance_constants():
    from app.domain import balance
    ctx = rewards.RewardContext(quests_done=max(balance.ACHIEVEMENT_QUEST_COUNTS), current_streak=0, hard_quests_completed=0, reputation=0, level=1)
    matched_codes = {r.item_code for r in rewards.matching_rules(ctx, rewards.ACHIEVEMENT_RULES)}
    for n in balance.ACHIEVEMENT_QUEST_COUNTS:
        assert f"quests_{n}" in matched_codes


def test_referral_rules_scale_with_balance_constants():
    from app.domain import balance
    ctx = rewards.RewardContext(
        quests_done=0, current_streak=0, hard_quests_completed=0, reputation=0, level=1,
        confirmed_referrals=max(balance.REFERRAL_MILESTONES),
    )
    matched_codes = {r.item_code for r in rewards.matching_rules(ctx, rewards.REFERRAL_RULES)}
    for n in balance.REFERRAL_MILESTONES:
        assert rewards.REFERRAL_TITLE_CODES[n] in matched_codes


def test_referral_rules_only_grant_reached_milestones():
    ctx = rewards.RewardContext(
        quests_done=0, current_streak=0, hard_quests_completed=0, reputation=0, level=1,
        confirmed_referrals=1,
    )
    matched_codes = {r.item_code for r in rewards.matching_rules(ctx, rewards.REFERRAL_RULES)}
    assert matched_codes == {rewards.REFERRAL_TITLE_CODES[1]}  # только первый порог, не 5/15/30
