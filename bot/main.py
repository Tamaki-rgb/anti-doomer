import logging
from telegram import Update
from telegram.ext import (
    Application, MessageHandler, CommandHandler,
    CallbackQueryHandler, PreCheckoutQueryHandler, filters,
)
from bot.config import BOT_TOKEN
from bot.handlers.registration import build_registration_handler, switch_guild, switch_guild_callback
from bot.handlers.quest import build_quest_handler, build_quest_result_handler, handle_vote, my_quests, menu_new_quest_callback, handle_support_cheer
from bot.handlers.profile import show_profile, show_leaderboard, show_history, show_help, show_members, show_stats, open_profile_callback
from bot.handlers.guild import on_bot_added_to_group, register_guild_command, join_guild_command, show_join_guild_intro
from bot.handlers.settings import build_settings_handler
from bot.handlers.admin import (
    admin_panel, grant_premium, revoke_premium, grant_guild_premium_cmd,
    grant_title_cmd, grant_card_cmd, add_title_cmd, list_titles_cmd,
    list_cards_cmd, bot_stats, build_add_card_handler, whois, my_id,
    build_admin_panel_handler, admin_menu_callback, rewards_status,
)
from bot.handlers.inventory import my_titles, set_title_callback, my_cards, set_card_callback, set_emoji, set_emoji_callback, set_note
from bot.handlers.donate import donate_menu, donate_callback, precheckout_handler, successful_payment_handler
from bot.handlers.guild_manage import guild_info, guild_stats, promote_user, demote_user, my_gifs, delete_gif, build_upload_gif_handler
from bot.scheduler.deadline_checker import start_scheduler
from bot.locales import menu_regex

logging.basicConfig(format="%(asctime)s — %(name)s — %(levelname)s — %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

async def post_init(app: Application) -> None:
    start_scheduler(app)

    # Автосидирование каталога титулов. Раньше единственным способом
    # добавить титул/карточку в каталог был ручной /add_title или /add_card —
    # ни разу не выполненный для кодов, на которые ссылается auto_rewards.py.
    # Из-за этого автонаграды НИКОГДА не выдавались и НИКАКИХ уведомлений
    # об этом не было — check_quest_rewards() тихо получал "код не найден"
    # и молча ничего не делал. Титулы не требуют внешних ассетов, поэтому
    # их можно безопасно и идемпотентно засеять на каждом старте.
    from db.session import get_session
    from bot.services.auto_rewards import seed_default_titles, get_missing_reward_codes
    db = get_session()
    try:
        added = seed_default_titles(db)
        missing = get_missing_reward_codes(db)
    finally:
        db.close()

    if added:
        logger.info("Каталог титулов: добавлено %d новых — %s", len(added), added)
    if missing["cards"]:
        logger.warning(
            "ВНИМАНИЕ: %d кодов карточек отсутствуют в каталоге, их автонаграды "
            "работать НЕ будут, пока не добавишь через /add_card <код> <Название> "
            "+ картинка: %s. Подробности — команда /rewards_status.",
            len(missing["cards"]), missing["cards"],
        )

    logger.info("Anti-Doomer V3.3 запущен!")

def main() -> None:
    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()

    app.add_handler(build_registration_handler())
    app.add_handler(build_settings_handler())
    app.add_handler(build_quest_handler())
    app.add_handler(build_quest_result_handler())
    app.add_handler(build_upload_gif_handler())
    app.add_handler(build_add_card_handler())
    app.add_handler(build_admin_panel_handler())

    app.add_handler(CallbackQueryHandler(handle_vote,           pattern=r"^vote_(yes|no):\d+$"))
    app.add_handler(CallbackQueryHandler(show_join_guild_intro,  pattern=r"^join_guild_intro$"))
    app.add_handler(CallbackQueryHandler(open_profile_callback,  pattern=r"^open_profile$"))
    app.add_handler(CallbackQueryHandler(admin_menu_callback,     pattern=r"^admin:"))
    app.add_handler(CallbackQueryHandler(handle_support_cheer,  pattern=r"^support_cheer:\d+:\d+$"))
    app.add_handler(CallbackQueryHandler(menu_new_quest_callback,pattern=r"^menu:new_quest$"))
    app.add_handler(CallbackQueryHandler(switch_guild_callback,  pattern=r"^switch_guild:"))
    app.add_handler(CallbackQueryHandler(set_title_callback,     pattern=r"^set_title:"))
    app.add_handler(CallbackQueryHandler(set_card_callback,      pattern=r"^set_card:"))
    app.add_handler(CallbackQueryHandler(set_emoji_callback,     pattern=r"^set_emoji:"))
    app.add_handler(CallbackQueryHandler(donate_callback,        pattern=r"^donate:"))

    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_MY_QUESTS")),        my_quests))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_PROFILE")),           show_profile))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_STATS")),             show_stats))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_LEADERBOARD")),       show_leaderboard))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_HISTORY")),           show_history))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_HELP")),              show_help))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_SUPPORT")),           donate_menu))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_SWITCH_GUILD")),      switch_guild))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS,   on_bot_added_to_group))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT,              successful_payment_handler))

    for cmd, fn in [
        ("help",           show_help),
        ("stats",          show_stats),
        ("members",        show_members),
        ("guild_info",     guild_info),
        ("guild_stats",    guild_stats),
        ("promote",        promote_user),
        ("demote",         demote_user),
        ("my_gifs",        my_gifs),
        ("delete_gif",     delete_gif),
        ("my_titles",      my_titles),
        ("my_cards",       my_cards),
        ("set_emoji",      set_emoji),
        ("set_note",       set_note),
        ("myid",           my_id),
        ("join",           join_guild_command),
        ("register_guild", register_guild_command),
        ("whois",          whois),
        ("grant_premium",  grant_premium),
        ("revoke_premium", revoke_premium),
        ("grant_guild_premium", grant_guild_premium_cmd),
        ("grant_title",    grant_title_cmd),
        ("grant_card",     grant_card_cmd),
        ("add_title",      add_title_cmd),
        ("list_titles",    list_titles_cmd),
        ("list_cards",     list_cards_cmd),
        ("bot_stats",      bot_stats),
        ("rewards_status", rewards_status),
    ]:
        app.add_handler(CommandHandler(cmd, fn))

    app.add_handler(PreCheckoutQueryHandler(precheckout_handler))
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
