from app.domain.effects import apply_reward_modifiers, compute_reward_modifiers


def test_no_equipped_items_means_no_change():
    rep, xp = apply_reward_modifiers(40, 70, [])
    assert (rep, xp) == (40, 70)


def test_xp_mult_applies():
    rep, xp = apply_reward_modifiers(40, 70, [{"xp_mult": 1.5}])
    assert xp == 105
    assert rep == 40


def test_multiple_items_stack_multiplicatively():
    mods = compute_reward_modifiers([{"xp_mult": 1.1}, {"xp_mult": 1.1}])
    assert round(mods.xp_mult, 4) == round(1.1 * 1.1, 4)


def test_flat_and_mult_combine():
    rep, xp = apply_reward_modifiers(100, 100, [{"reputation_mult": 2.0}, {"reputation_flat": 5}])
    assert rep == 205  # 100 * 2.0 + 5


def test_unknown_effect_key_is_ignored_not_fatal():
    rep, xp = apply_reward_modifiers(10, 10, [{"totally_unknown_effect": 999}])
    assert (rep, xp) == (10, 10)


def test_negative_result_is_clamped_to_zero():
    rep, xp = apply_reward_modifiers(10, 10, [{"reputation_flat": -100}])
    assert rep == 0
