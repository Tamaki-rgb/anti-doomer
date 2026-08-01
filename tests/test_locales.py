from app.bot.locales import check_locale_completeness, get_locale
from app.domain import balance


def test_all_locales_have_same_keys():
    missing = check_locale_completeness()
    assert missing == {}, f"Расхождение ключей локалей: {missing}"


def test_get_locale_falls_back_to_english_for_unknown_code():
    t = get_locale("xx-unknown")
    assert t is get_locale("en")


def test_get_title_and_get_level_name_work_for_every_locale():
    for code in ["ru", "en", "es", "kk", "tr"]:
        t = get_locale(code)
        assert isinstance(t.get_title(0), str) and t.get_title(0)
        assert isinstance(t.get_level_name(1), str) and t.get_level_name(1)


def test_every_locale_has_a_name_for_every_level_and_reputation_tier():
    """
    Регрессионный тест: расширение XP_PER_LEVEL/REPUTATION_TITLE_TIERS в
    balance.py без добавления соответствующих названий во ВСЕХ локалях падало
    рантайм-ошибкой (KeyError/IndexError) прямо у живого пользователя при
    показе профиля — это уже случалось при добавлении уровней 6-30. Теперь
    проверяем явно и заранее, на этапе тестов, а не на проде.
    """
    for code in ["ru", "en", "es", "kk", "tr"]:
        t = get_locale(code)
        for level in range(1, balance.MAX_LEVEL + 1):
            name = t.get_level_name(level)
            assert isinstance(name, str) and name, f"{code}: нет названия для уровня {level}"
        for tier_index in range(len(balance.REPUTATION_TITLE_TIERS)):
            low = balance.REPUTATION_TITLE_TIERS[tier_index][0]
            name = t.get_title(low)
            assert isinstance(name, str) and name, f"{code}: нет названия для тира репутации #{tier_index}"
