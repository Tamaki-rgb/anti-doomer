from app.domain import balance
from app.domain.enums import QuestDifficulty, QuestType


def test_base_reward_for_each_difficulty():
    assert balance.base_reward_for(QuestDifficulty.EASY) == (10, 15)
    assert balance.base_reward_for(QuestDifficulty.MEDIUM) == (20, 35)
    assert balance.base_reward_for(QuestDifficulty.HARD) == (40, 70)


def test_base_reward_for_group_quest_gives_more_reputation_same_xp():
    solo_points, solo_xp = balance.base_reward_for(QuestDifficulty.MEDIUM, QuestType.SOLO.value)
    group_points, group_xp = balance.base_reward_for(QuestDifficulty.MEDIUM, QuestType.GROUP.value)

    assert group_xp == solo_xp  # XP не зависит от типа квеста
    assert group_points > solo_points  # репутация — да, зависит (см. GROUP_QUEST_REPUTATION_MULTIPLIER)
    assert group_points == round(solo_points * balance.GROUP_QUEST_REPUTATION_MULTIPLIER)


def test_level_for_xp_boundaries():
    assert balance.level_for_xp(0) == 1
    assert balance.level_for_xp(99) == 1
    assert balance.level_for_xp(100) == 2
    assert balance.level_for_xp(1000) == 5
    assert balance.level_for_xp(999_999) == balance.MAX_LEVEL


def test_reputation_tier_index_boundaries():
    assert balance.reputation_tier_index(0) == 0
    assert balance.reputation_tier_index(50) == 0
    assert balance.reputation_tier_index(51) == 1
    assert balance.reputation_tier_index(999_999) == len(balance.REPUTATION_TITLE_TIERS) - 1


def test_votes_needed_small_guild_ignores_difficulty():
    assert balance.votes_needed(5, "easy") == 2
    assert balance.votes_needed(5, "hard") == 2


def test_votes_needed_large_guild_scales_with_difficulty():
    assert balance.votes_needed(25, "easy") == 3
    assert balance.votes_needed(25, "medium") == 5
    assert balance.votes_needed(25, "hard") == 8


def test_next_reputation_tier_threshold_none_at_max():
    assert balance.next_reputation_tier_threshold(999_999) is None
    low, idx = balance.next_reputation_tier_threshold(0)
    assert (low, idx) == (51, 1)
