import logging
from telegram.ext import (
    Application, MessageHandler, CommandHandler,
    CallbackQueryHandler, PreCheckoutQueryHandler, filters,
)

from bot.config import BOT_TOKEN
from bot.handlers.registration import (
    build_registration_handler, switch_guild, switch_guild_callback,
)
from bot.handlers.quest import (
    build_quest_handler, build_quest_result_handler,
    handle_vote, my_quests, menu_new_quest_callback,
    handle_support_cheer,
)
from bot.handlers.profile import (
    show_profile, show_leaderboard, show_history, show_help, show_members,
)
from bot.handlers.guild import (
    on_bot_added_to_group, register_guild_command, join_guild_command,
)
from bot.handlers.guild_manage import (
    guild_info, guild_stats, promote_user, demote_user,
    my_gifs, delete_gif, build_upload_gif_handler,
)
from bot.handlers.donate import (
    donate_menu, donate_callback,
    precheckout_handler, successful_payment_handler,
)
from bot.handlers.settings import build_settings_handler
from bot.handlers.admin import (
    admin_panel, grant_premium, revoke_premium,
    grant_guild_premium_cmd, grant_title_cmd, grant_card_cmd,
    add_title_cmd, list_titles_cmd,
    list_cards_cmd, bot_stats, build_add_card_handler,
    whois, my_id,
)
from bot.handlers.inventory import (
    my_titles, set_title_callback,
    my_cards, set_card_callback,
    set_emoji, set_emoji_callback,
    set_note,
)
from bot.scheduler.deadline_checker import start_scheduler

logging.basicConfig(
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def post_init(app: Application) -> None:
    start_scheduler(app)
    logger.info("Anti-Doomer V3.3 запущен!")


def main() -> None:
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    # ── Регистрация ──────────────────────────────────────────
    app.add_handler(build_registration_handler())

    # ── Настройки ────────────────────────────────────────────
    app.add_handler(build_settings_handler())

    # ── Квесты ───────────────────────────────────────────────
    app.add_handler(build_quest_handler())
    app.add_handler(build_quest_result_handler())
    app.add_handler(CallbackQueryHandler(handle_vote,
                    pattern=r"^vote_(yes|no):\d+$"))
    app.add_handler(CallbackQueryHandler(handle_support_cheer,
                    pattern=r"^support_cheer:\d+:\d+$"))
    app.add_handler(CallbackQueryHandler(menu_new_quest_callback,
                    pattern=r"^menu:new_quest$"))

    # ── Смена гильдии ────────────────────────────────────────
    app.add_handler(MessageHandler(filters.Regex("^⚔️ Сменить гильдию$"), switch_guild))
    app.add_handler(CallbackQueryHandler(switch_guild_callback, pattern=r"^switch_guild:"))

    # ── Главное меню ─────────────────────────────────────────
    app.add_handler(MessageHandler(filters.Regex("^👤 Профиль$"),        show_profile))
    app.add_handler(MessageHandler(filters.Regex("^🏆 Лидеры$"),          show_leaderboard))
    app.add_handler(MessageHandler(filters.Regex("^📖 История гильдии$"), show_history))
    app.add_handler(MessageHandler(filters.Regex("^🗡 Мои квесты$"),       my_quests))
    app.add_handler(MessageHandler(filters.Regex("^❓ Помощь$"),           show_help))
    app.add_handler(MessageHandler(filters.Regex("^💎 Поддержать$"),       donate_menu))
    # ⚙️ Настройки обрабатывается через build_settings_handler() выше

    # ── Донат ────────────────────────────────────────────────
    app.add_handler(CallbackQueryHandler(donate_callback,  pattern=r"^donate:"))
    app.add_handler(PreCheckoutQueryHandler(precheckout_handler))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_handler))

    # ── Инвентарь ────────────────────────────────────────────
    app.add_handler(CallbackQueryHandler(set_title_callback, pattern=r"^set_title:"))
    app.add_handler(CallbackQueryHandler(set_card_callback,  pattern=r"^set_card:"))
    app.add_handler(CallbackQueryHandler(set_emoji_callback, pattern=r"^set_emoji:"))

    # ── Медиатека ────────────────────────────────────────────
    app.add_handler(build_upload_gif_handler())

    # ── Добавление карточек (админ) ──────────────────────────
    app.add_handler(build_add_card_handler())

    # ── Команды пользователя ─────────────────────────────────
    app.add_handler(CommandHandler("help",           show_help))
    app.add_handler(CommandHandler("settings",       show_profile))  # /settings → профиль как fallback
    app.add_handler(CommandHandler("members",        show_members))
    app.add_handler(CommandHandler("guild_info",     guild_info))
    app.add_handler(CommandHandler("guild_stats",    guild_stats))
    app.add_handler(CommandHandler("promote",        promote_user))
    app.add_handler(CommandHandler("demote",         demote_user))
    app.add_handler(CommandHandler("my_gifs",        my_gifs))
    app.add_handler(CommandHandler("delete_gif",     delete_gif))
    app.add_handler(CommandHandler("my_titles",      my_titles))
    app.add_handler(CommandHandler("my_cards",       my_cards))
    app.add_handler(CommandHandler("set_emoji",      set_emoji))
    app.add_handler(CommandHandler("set_note",       set_note))
    app.add_handler(CommandHandler("myid",           my_id))
    app.add_handler(CommandHandler("join",           join_guild_command))
    app.add_handler(CommandHandler("register_guild", register_guild_command))

    # ── Команды только админ ─────────────────────────────────
    app.add_handler(CommandHandler("admin",               admin_panel))
    app.add_handler(CommandHandler("grant_premium",       grant_premium))
    app.add_handler(CommandHandler("revoke_premium",      revoke_premium))
    app.add_handler(CommandHandler("grant_guild_premium", grant_guild_premium_cmd))
    app.add_handler(CommandHandler("grant_title",         grant_title_cmd))
    app.add_handler(CommandHandler("grant_card",          grant_card_cmd))
    app.add_handler(CommandHandler("add_title",           add_title_cmd))
    app.add_handler(CommandHandler("list_titles",         list_titles_cmd))
    app.add_handler(CommandHandler("list_cards",          list_cards_cmd))
    app.add_handler(CommandHandler("bot_stats",           bot_stats))
    app.add_handler(CommandHandler("whois",               whois))

    # ── Группа ───────────────────────────────────────────────
    app.add_handler(MessageHandler(
        filters.StatusUpdate.NEW_CHAT_MEMBERS, on_bot_added_to_group))

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
