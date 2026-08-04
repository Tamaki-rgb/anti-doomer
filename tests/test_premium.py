from datetime import datetime, timedelta

import pytest

from app.services import guild_service, item_service, rewards_service, user_service


def _make_user(db, tg_id=1):
    return user_service.create_user(db, telegram_user_id=tg_id, hero_name="H", motivation="m", main_goal="g")


def test_revoke_personal_premium_clears_emoji_note_and_card(db):
    """Найденный баг: раньше revoke снимал только is_premium/premium_until, остальное оставалось навсегда."""
    rewards_service.seed_default_titles(db)
    user = _make_user(db)
    item_service.add_to_catalog(db, "card", "premium", "Покровитель", image_file_id="fake_file_id")
    user_service.grant_personal_premium(db, user, days=30)
    rewards_service.grant_premium_card(db, user.id)
    user.custom_emoji = "🔥"
    user.personal_note = "мой девиз"
    db.flush()

    user_service.revoke_personal_premium(db, user)

    assert user.is_premium is False
    assert user.premium_until is None
    assert user.custom_emoji is None
    assert user.personal_note is None
    assert item_service.get_user_items(db, user.id, "card") == []


def test_revoke_personal_premium_is_idempotent_without_card(db):
    """Не должно падать, если карточки premium никогда не было (например, Premium выдавали ДО фикса admin.py)."""
    user = _make_user(db)
    user_service.grant_personal_premium(db, user, days=30)

    user_service.revoke_personal_premium(db, user)  # не должно бросить исключение

    assert user.is_premium is False


def test_get_users_with_premium_expiring_in_matches_exact_day(db):
    now = datetime.now()
    in_3_days = _make_user(db, tg_id=1)
    in_3_days.is_premium = True
    in_3_days.premium_until = now + timedelta(days=3, hours=1)
    in_1_day = _make_user(db, tg_id=2)
    in_1_day.is_premium = True
    in_1_day.premium_until = now + timedelta(days=1, hours=2)
    db.flush()

    result_3d = user_service.get_users_with_premium_expiring_in(db, 3)
    result_1d = user_service.get_users_with_premium_expiring_in(db, 1)

    assert [u.id for u in result_3d] == [in_3_days.id]
    assert [u.id for u in result_1d] == [in_1_day.id]


def test_is_guild_premium_active_respects_expiry():
    class FakeGuild:
        pass

    active = FakeGuild()
    active.is_premium = True
    active.premium_until = datetime.now() + timedelta(days=1)
    assert guild_service.is_guild_premium_active(active) is True

    expired = FakeGuild()
    expired.is_premium = True
    expired.premium_until = datetime.now() - timedelta(days=1)
    assert guild_service.is_guild_premium_active(expired) is False

    not_premium = FakeGuild()
    not_premium.is_premium = False
    not_premium.premium_until = None
    assert guild_service.is_guild_premium_active(not_premium) is False

    unlimited = FakeGuild()
    unlimited.is_premium = True
    unlimited.premium_until = None
    assert guild_service.is_guild_premium_active(unlimited) is True  # обратная совместимость — "бессрочный"


def test_revoke_guild_premium_clears_status_but_keeps_media(db):
    """Найденный баг: раньше Guild Premium вообще не проверялся на истечение — is_premium оставался True навсегда."""
    from app.services import media_service

    guild = guild_service.create_guild(db, telegram_chat_id=100, title="Test Guild")
    guild_service.extend_premium(db, guild, days=30)
    media_service.add_guild_media(db, guild.id, "success", "file_id_123", uploaded_by=1)

    guild_service.revoke_guild_premium(db, guild)

    assert guild.is_premium is False
    assert guild.premium_until is None
    # Гифки НЕ удаляются — вернутся автоматически при повторной покупке
    assert media_service.get_random_guild_gif(db, guild.id, "success") == "file_id_123"


def test_get_guilds_with_premium_expiring_in_matches_exact_day(db):
    now = datetime.now()
    guild = guild_service.create_guild(db, telegram_chat_id=100, title="Test Guild")
    guild.is_premium = True
    guild.premium_until = now + timedelta(days=2, hours=3)
    db.flush()

    assert [g.id for g in guild_service.get_guilds_with_premium_expiring_in(db, 2)] == [guild.id]
    assert guild_service.get_guilds_with_premium_expiring_in(db, 3) == []


def test_guild_media_is_isolated_between_premium_guilds(db):
    """Гифки Гильдии А никогда не должны попадать Гильдии Б, даже если обе Premium."""
    from app.services import media_service

    guild_a = guild_service.create_guild(db, telegram_chat_id=100, title="Guild A")
    guild_b = guild_service.create_guild(db, telegram_chat_id=200, title="Guild B")
    guild_service.extend_premium(db, guild_a, days=30)
    guild_service.extend_premium(db, guild_b, days=30)
    media_service.add_guild_media(db, guild_a.id, "success", "gif_from_a", uploaded_by=1)
    media_service.add_guild_media(db, guild_b.id, "success", "gif_from_b", uploaded_by=2)

    assert media_service.get_random_guild_gif(db, guild_a.id, "success") == "gif_from_a"
    assert media_service.get_random_guild_gif(db, guild_b.id, "success") == "gif_from_b"


@pytest.mark.asyncio
async def test_admin_grant_premium_command_also_grants_the_card(db):
    """
    Найденный баг: /grant_premium вызывал только grant_personal_premium
    (статус), но НЕ grant_premium_card — в отличие от реальной покупки
    через /donate. Пользователь получал Premium-статус, но не карточку.
    """
    from unittest.mock import AsyncMock, MagicMock

    from app.bot.handlers import admin as admin_handlers
    from app.config import ADMIN_USER_ID

    rewards_service.seed_default_titles(db)
    item_service.add_to_catalog(db, "card", "premium", "Покровитель", image_file_id="fake_file_id")
    user = user_service.create_user(db, telegram_user_id=555, hero_name="Тестовый", motivation="m", main_goal="g")

    update = MagicMock()
    update.message.reply_to_message = None
    update.message.reply_text = AsyncMock()
    update.effective_user.id = ADMIN_USER_ID
    context = MagicMock()
    context.args = [str(user.telegram_user_id)]
    context.bot.send_message = AsyncMock()
    context.bot.send_photo = AsyncMock()

    await admin_handlers.grant_premium(update, context)

    db.expire_all()
    refreshed = user_service.get_user_by_telegram_id(db, 555)
    assert refreshed.is_premium is True
    assert item_service.get_user_items(db, refreshed.id, "card") != []
    context.bot.send_photo.assert_awaited_once()  # карточка реально отправлена пользователю
