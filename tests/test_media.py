from unittest.mock import AsyncMock, MagicMock

import pytest

from app.bot.media import send_guild_gif
from app.services import guild_service, media_service


@pytest.mark.asyncio
async def test_premium_guild_custom_gif_delivered_to_any_chat_id_including_dm(db):
    """
    Сценарий из чата: пользователь состоит в Premium-гильдии, отвечает на
    обязательство в ЛИЧКЕ (chat_id — его личный чат, не чат гильдии) — должен
    получить кастомную гифку своей гильдии, а не случайную из общих.
    """
    guild = guild_service.create_guild(db, telegram_chat_id=100, title="Premium Guild")
    guild_service.extend_premium(db, guild, days=30)
    media_service.add_guild_media(db, guild.id, "success", "premium_gif_file_id", uploaded_by=1)

    bot = MagicMock()
    bot.send_animation = AsyncMock()

    await send_guild_gif(bot, chat_id=999, media_type="success", db=db, guild_id=guild.id)

    bot.send_animation.assert_awaited_once_with(chat_id=999, animation="premium_gif_file_id")


@pytest.mark.asyncio
async def test_non_premium_guild_falls_back_to_local_gif(db):
    """Найденный баг (уже исправлен): раньше гифки оставались доступны навсегда после первой загрузки."""
    guild = guild_service.create_guild(db, telegram_chat_id=100, title="Expired Guild")
    # Гильдия НЕ premium (или Premium истёк) — is_premium=False по умолчанию.
    media_service.add_guild_media(db, guild.id, "success", "should_not_be_used", uploaded_by=1)

    bot = MagicMock()
    bot.send_animation = AsyncMock()

    await send_guild_gif(bot, chat_id=999, media_type="success", db=db, guild_id=guild.id)

    if bot.send_animation.await_count:
        _, kwargs = bot.send_animation.call_args
        assert kwargs.get("animation") != "should_not_be_used"
