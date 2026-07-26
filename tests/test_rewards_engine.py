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


def test_achievement_rules_scale_with_balance_constants():
    from app.domain import balance
    ctx = rewards.RewardContext(quests_done=max(balance.ACHIEVEMENT_QUEST_COUNTS), current_streak=0, hard_quests_completed=0, reputation=0, level=1)
    matched_codes = {r.item_code for r in rewards.matching_rules(ctx, rewards.ACHIEVEMENT_RULES)}
    for n in balance.ACHIEVEMENT_QUEST_COUNTS:
        assert f"quests_{n}" in matched_codes
