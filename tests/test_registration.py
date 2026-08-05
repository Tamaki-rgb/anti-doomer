import pytest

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


@pytest.mark.asyncio
async def test_set_note_strips_markdown_breaking_chars_and_warns_on_truncation(db):
    """
    Найденный баг (тот же класс, что и hero_name/main_goal): personal_note
    подставляется без экранирования в Markdown ("_{note}_") и в профиле, и в
    подтверждении сохранения — без очистки пользователь мог сломать себе же
    показ профиля.
    """
    from unittest.mock import AsyncMock, MagicMock

    from app.bot.handlers.inventory import set_note
    from app.services import user_service as user_service_module

    user = user_service_module.create_user(db, telegram_user_id=1, hero_name="H", motivation="m", main_goal="g")
    user_service_module.grant_personal_premium(db, user, days=30)
    db.flush()

    update = MagicMock()
    update.effective_user.id = 1
    update.message.reply_text = AsyncMock()
    context = MagicMock()
    context.args = ["*Мой".split()[0], "девиз_[тест]`" + "x" * 70]  # ломающие символы + превышение длины

    await set_note(update, context)

    db.expire_all()
    refreshed = user_service_module.get_user_by_telegram_id(db, 1)
    assert "*" not in refreshed.personal_note
    assert "_" not in refreshed.personal_note
    assert "`" not in refreshed.personal_note
    assert "[" not in refreshed.personal_note
    assert len(refreshed.personal_note) <= 60
    # Должно быть 2 сообщения: подтверждение + предупреждение об обрезании
    assert update.message.reply_text.await_count == 2
