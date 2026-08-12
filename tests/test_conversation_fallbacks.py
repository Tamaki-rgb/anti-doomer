import inspect

import pytest
from telegram.ext import ConversationHandler


def test_all_conversation_fallback_callbacks_are_coroutines():
    """
    Найденный баг: `lambda u, c: ConversationHandler.END` в fallbacks трёх
    ConversationHandler-ов (admin.py x2, commitments.py, guild_manage.py) —
    python-telegram-bot всегда делает `await self.callback(...)`, а
    синхронный lambda возвращает голый int, не корутину, что кидает
    `TypeError: object int can't be used in 'await' expression` у любого,
    кто набрал /cancel в этих потоках. Проверяем механически, что у ВСЕХ
    ConversationHandler-ов в проекте fallback-коллбэки — настоящие корутины,
    чтобы этот баг не мог тихо вернуться в новом хендлере.
    """
    from app.bot.handlers.admin import build_add_card_handler, build_admin_panel_handler
    from app.bot.handlers.commitments import build_commit_add_handler
    from app.bot.handlers.guild_manage import build_upload_gif_handler
    from app.bot.handlers.quest import build_quest_handler, build_quest_result_handler
    from app.bot.handlers.registration import build_registration_handler
    from app.bot.handlers.settings import build_settings_handler

    builders = [
        build_add_card_handler, build_admin_panel_handler, build_commit_add_handler,
        build_upload_gif_handler, build_quest_handler, build_quest_result_handler,
        build_registration_handler, build_settings_handler,
    ]
    for builder in builders:
        handler: ConversationHandler = builder()
        for fallback in handler.fallbacks:
            assert inspect.iscoroutinefunction(fallback.callback), (
                f"{builder.__name__}: fallback {fallback} — не корутина, "
                f"PTB упадёт с TypeError на await"
            )


@pytest.mark.asyncio
async def test_admin_cancel_conversation_ends_without_crashing():
    from unittest.mock import AsyncMock, MagicMock

    from app.bot.handlers.admin import _cancel_conversation

    update = MagicMock()
    update.message.reply_text = AsyncMock()
    context = MagicMock()

    result = await _cancel_conversation(update, context)

    assert result == ConversationHandler.END
    update.message.reply_text.assert_awaited_once()


@pytest.mark.asyncio
async def test_commitments_cancel_conversation_ends_without_crashing():
    from unittest.mock import AsyncMock, MagicMock

    from app.bot.handlers.commitments import _cancel_conversation

    update = MagicMock()
    update.message.reply_text = AsyncMock()
    context = MagicMock()

    result = await _cancel_conversation(update, context)

    assert result == ConversationHandler.END
    update.message.reply_text.assert_awaited_once()


@pytest.mark.asyncio
async def test_guild_manage_cancel_conversation_ends_without_crashing(db):
    from unittest.mock import AsyncMock, MagicMock

    from app.bot.handlers.guild_manage import _cancel_conversation

    update = MagicMock()
    update.message.reply_text = AsyncMock()
    update.effective_user.id = 999999  # незарегистрированный — должен всё равно не упасть
    context = MagicMock()

    result = await _cancel_conversation(update, context)

    assert result == ConversationHandler.END
    update.message.reply_text.assert_awaited_once()
