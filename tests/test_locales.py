from app.bot.locales import check_locale_completeness, get_locale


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
