"""
Regression-тест на баг из прода: выдача Guild Premium в админ-панели искала
введённое число как Telegram ID ПОЛЬЗОВАТЕЛЯ, хотя админ присылал ID ЧАТА
гильдии — результат "Пользователь не найден" при абсолютно верном вводе.
"""
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.bot.handlers import admin
from app.config import ADMIN_USER_ID
from app.services import guild_service


def _make_text_update(text: str, user_id: int = ADMIN_USER_ID):
    message = MagicMock()
    message.text = text
    message.reply_text = AsyncMock()
    update = MagicMock()
    update.message = message
    update.callback_query = None
    update.effective_user.id = user_id
    context = MagicMock()
    context.user_data = {"admin_action": "grant_premium:guild"}
    return update, context, message


@pytest.mark.asyncio
async def test_guild_premium_grant_by_chat_id_works(db):
    guild = guild_service.create_guild(db, telegram_chat_id=-100123456789, title="Тестовая гильдия")
    chat_id = guild.telegram_chat_id

    update, context, message = _make_text_update(str(chat_id))
    await admin.admin_handle_text(update, context)

    replies = [c.args[0] for c in message.reply_text.call_args_list]
    assert any("Guild Premium" in r for r in replies)

    # admin_handle_text работает в СВОЁМ session_scope() (другая сессия) —
    # forces свежий SELECT вместо закэшированного identity-map объекта
    # текущей фикстурной сессии (это тестовая тонкость SQLAlchemy, не
    # связана с продакшен-кодом: там каждый запрос — новая сессия).
    db.expire_all()
    refreshed = guild_service.get_guild_by_chat_id(db, chat_id)
    assert refreshed.is_premium is True


@pytest.mark.asyncio
async def test_guild_premium_grant_with_wrong_id_gives_clear_error(db):
    guild_service.create_guild(db, telegram_chat_id=-100999, title="Другая гильдия")

    update, context, message = _make_text_update("111222333")  # похоже на user id, не chat_id
    await admin.admin_handle_text(update, context)

    replies = [c.args[0] for c in message.reply_text.call_args_list]
    assert any("не найдена" in r and "chat_id" in r for r in replies)
