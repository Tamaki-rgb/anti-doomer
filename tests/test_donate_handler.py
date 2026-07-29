"""
Regression-тесты на баги, найденные пользователем в проде:
- двойной вызов query.answer() ронял ветки already_personal/already_guild
  (Telegram API разрешает вызвать answerCallbackQuery только один раз);
- покупка Guild Premium не проверяла, что покупатель — владелец гильдии,
  хотя текст обещал это ограничение.
"""
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.bot.handlers import donate
from app.domain.enums import GuildRole
from app.services import guild_service, user_service


def _make_callback_update(callback_data: str, from_user_id: int):
    query = MagicMock()
    query.data = callback_data
    query.from_user.id = from_user_id
    query.answer = AsyncMock()
    query.edit_message_text = AsyncMock()
    query.message = MagicMock()
    query.message.reply_text = AsyncMock()
    update = MagicMock()
    update.callback_query = query
    context = MagicMock()
    context.bot.send_invoice = AsyncMock()
    return update, context, query


@pytest.fixture()
def guild_with_owner(db):
    owner = user_service.create_user(db, telegram_user_id=111, hero_name="Владелец", motivation="m", main_goal="g")
    member = user_service.create_user(db, telegram_user_id=222, hero_name="Участник", motivation="m", main_goal="g")
    guild = guild_service.create_guild(db, telegram_chat_id=999, title="Гильдия")
    user_service.join_guild(db, owner, guild, role=GuildRole.OWNER.value)
    user_service.join_guild(db, member, guild, role=GuildRole.MEMBER.value)
    return owner, member, guild


@pytest.mark.parametrize("action", ["already_personal", "already_guild", "guild_premium", "personal_premium", "coffee"])
@pytest.mark.asyncio
async def test_answer_called_exactly_once(db, guild_with_owner, action):
    owner, _member, _guild = guild_with_owner
    update, context, query = _make_callback_update(f"donate:{action}", owner.telegram_user_id)

    await donate.donate_callback(update, context)

    assert query.answer.call_count == 1, "answerCallbackQuery должен вызываться ровно один раз"


@pytest.mark.asyncio
async def test_non_owner_blocked_from_guild_premium(db, guild_with_owner):
    _owner, member, _guild = guild_with_owner
    update, context, query = _make_callback_update("donate:guild_premium", member.telegram_user_id)

    await donate.donate_callback(update, context)

    query.answer.assert_called_once()
    alert_text = query.answer.call_args.args[0] if query.answer.call_args.args else None
    assert alert_text  # непустой алерт-текст
    query.edit_message_text.assert_not_called()  # не должен дойти до экрана оплаты


@pytest.mark.asyncio
async def test_owner_can_reach_guild_premium_screen(db, guild_with_owner):
    owner, _member, _guild = guild_with_owner
    update, context, query = _make_callback_update("donate:guild_premium", owner.telegram_user_id)

    await donate.donate_callback(update, context)

    query.edit_message_text.assert_called_once()


@pytest.mark.asyncio
async def test_non_owner_blocked_from_pay_guild(db, guild_with_owner):
    _owner, member, _guild = guild_with_owner
    update, context, query = _make_callback_update("donate:pay_guild", member.telegram_user_id)

    await donate.donate_callback(update, context)

    context.bot.send_invoice.assert_not_called()
