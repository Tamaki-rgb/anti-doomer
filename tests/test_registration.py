from app.bot.handlers.registration import MAX_FREE_TEXT_LENGTH, _sanitize_free_text


def test_sanitize_strips_markdown_breaking_characters():
    """
    Найденный баг: hero_name/main_goal подставляются без экранирования в
    Markdown-сообщения по всему боту (лидерборд, объявления гильдии и т.д.).
    Без очистки эти символы ломают отправку сообщения (BadRequest у Telegram).
    """
    assert _sanitize_free_text("*Тёмный* Лорд_[Хакер]`") == "Тёмный ЛордХакер"


def test_sanitize_strips_whitespace_and_caps_length():
    raw = "  " + "А" * 100 + "  "
    result = _sanitize_free_text(raw)
    assert result == "А" * MAX_FREE_TEXT_LENGTH


def test_sanitize_returns_empty_for_only_special_characters():
    assert _sanitize_free_text("***___```") == ""


def test_sanitize_keeps_normal_names_untouched():
    assert _sanitize_free_text("Иван Грозный") == "Иван Грозный"
    assert _sanitize_free_text("John O'Brien 2.0") == "John O'Brien 2.0"
