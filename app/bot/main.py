import logging

from telegram import Update
from telegram.error import BadRequest, NetworkError
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, ContextTypes,
    MessageHandler, PreCheckoutQueryHandler, filters,
)
from telegram.request import HTTPXRequest

from app.bot.handlers.admin import (
    add_card_cmd, add_title_cmd, analytics_cmd,
    bot_stats, build_add_card_handler, build_admin_panel_handler,
    grant_card_cmd, grant_guild_premium_cmd, grant_premium, grant_title_cmd,
    list_cards_cmd, list_titles_cmd, my_id, revoke_premium, rewards_status, whois,
)
from app.bot.handlers.admin_players import players_callback, players_command, players_input
from app.bot.handlers.review import review_callback
from app.bot.handlers.commitments import (
    build_commit_add_handler, commitment_answer_callback, commitment_back_callback,
    commitment_delete_confirm_callback, commitment_delete_execute_callback,
    commitment_open_callback, commitments_menu,
)
from app.bot.handlers.donate import (
    donate_callback, donate_menu, precheckout_handler, successful_payment_handler,
)
from app.bot.handlers.guild import (
    join_guild_command, on_bot_added_to_group, on_chat_migrated, register_guild_command,
    show_join_guild_intro, solo_mode_callback,
)
from app.bot.handlers.guild_manage import (
    build_upload_gif_handler, delete_gif, demote_user, guild_info,
    guild_stats, my_gifs, promote_user,
)
from app.bot.handlers.inventory import (
    my_cards, my_titles, set_card_callback, set_emoji, set_emoji_callback,
    set_note, set_title_callback,
)
from app.bot.handlers.profile import (
    global_leaderboard_callback, guild_history_callback, guild_switch_callback,
    leaderboard_back_callback, open_profile_callback, profile_pets_callback,
    profile_referrals_callback,
    profile_stats_callback, show_help, show_history, show_leaderboard,
    show_leaderboard_menu, show_members, show_profile, show_stats,
)
from app.bot.handlers.quest import (
    build_quest_handler, build_quest_result_handler, handle_support_cheer,
    handle_vote, my_quests,
)
from app.bot.handlers.registration import (
    build_registration_handler, switch_guild_callback,
)
from app.bot.handlers.settings import build_settings_handler
from app.bot.locales import check_locale_completeness, get_locale, menu_regex
from app.bot.scheduler.deadline_checker import recover_snoozed_reminders, start_scheduler
from app.config import ADMIN_USER_IDS, BOT_TOKEN
from app.db.session import session_scope
from app.services import rewards_service, user_service

logging.basicConfig(format="%(asctime)s — %(name)s — %(levelname)s — %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)


async def post_init(app: Application) -> None:
    scheduler = start_scheduler(app)
    # Сохраняем инстанс планировщика, чтобы хендлеры (например, "напомнить
    # позже" в обязательствах) могли ставить одноразовые джобы на него —
    # см. app/bot/handlers/commitments.py::_schedule_snooze_reminder.
    app.bot_data["scheduler"] = scheduler

    # Восстанавливаем напоминания "напомнить позже", которые могли потеряться
    # из-за рестарта бота между нажатием кнопки и срабатыванием одноразовой
    # джобы (см. recover_snoozed_reminders — джобы apscheduler не переживают
    # перезапуск процесса).
    await recover_snoozed_reminders(app)

    check_locale_completeness()

    # Автосидирование каталога титулов. Титулы не требуют внешних ассетов,
    # поэтому их можно безопасно и идемпотентно засеять на каждом старте.
    # Карточки — НЕ сидируются (нужна реальная картинка через /add_card),
    # см. app/services/rewards_service.py.
    with session_scope() as db:
        added = rewards_service.seed_default_titles(db)
        missing = rewards_service.get_missing_reward_codes(db)

    if added:
        logger.info("Каталог титулов: добавлено %d новых — %s", len(added), added)
    if missing["cards"]:
        logger.warning(
            "ВНИМАНИЕ: %d кодов карточек отсутствуют в каталоге, их автонаграды работать НЕ будут, "
            "пока не добавишь через /add_card <код> <Название> + картинка: %s. "
            "Подробности — команда /rewards_status.",
            len(missing["cards"]), missing["cards"],
        )

    logger.info("Anti-Doomer (пересобранная архитектура) запущен!")


async def global_error_handler(update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обрабатывает исключения в хендлерах. Ожидаемые Telegram-ошибки типа
    "message is not modified" и временные сетевые сбои игнорируются как
    шум, а реальные ошибки по-прежнему доходят до админа и пользователя.
    """
    import traceback

    err = context.error
    if isinstance(err, BadRequest) and "Message is not modified" in str(err):
        return
    if isinstance(err, NetworkError):
        logger.warning("Telegram network error during polling: %s", err)
        return

    tb = "".join(traceback.format_exception(None, err, err.__traceback__))
    logger.error("Необработанное исключение при обработке update:\n%s", tb)

    if isinstance(update, Update) and update.effective_message:
        try:
            lang = "en"
            if update.effective_user:
                with session_scope() as db:
                    user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
                    if user:
                        lang = user.language_code
            t = get_locale(lang)
            await update.effective_message.reply_text(t.ERROR_GENERIC)
        except Exception:
            logger.exception("Не удалось уведомить пользователя об ошибке")

    short_tb = tb[-3500:]  # лимит длины сообщения Telegram
    for admin_id in ADMIN_USER_IDS:
        try:
            await context.bot.send_message(chat_id=admin_id, text=f"⚠️ Ошибка в боте:\n<pre>{short_tb}</pre>", parse_mode="HTML")
        except Exception:
            logger.warning("Не удалось уведомить админа %s об ошибке", admin_id)


def main() -> None:
    # НАЙДЕННЫЙ БАГ (сетевые обрывы, httpx.ReadError во время get_updates):
    # PTB по умолчанию использует довольно короткие таймауты и общий пул
    # соединений на 1 сокет — на нестабильной сети/VPS это провоцирует
    # обрывы чаще, чем нужно, а long-polling запрос (get_updates) конкурирует
    # за тот же пул с обычными запросами (send_message и т.д.). Библиотека и
    # так ретраит NetworkError сама (см. global_error_handler ниже), но явные
    # таймауты и отдельный пул для get_updates снижают саму частоту обрывов.
    request = HTTPXRequest(
        connection_pool_size=8,
        connect_timeout=15.0,
        read_timeout=30.0,
        write_timeout=15.0,
        pool_timeout=5.0,
    )
    get_updates_request = HTTPXRequest(
        connection_pool_size=1,
        connect_timeout=15.0,
        read_timeout=40.0,
        pool_timeout=5.0,
    )
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .request(request)
        .get_updates_request(get_updates_request)
        .post_init(post_init)
        .build()
    )
    app.add_error_handler(global_error_handler)

    app.add_handler(MessageHandler(filters.ChatType.PRIVATE, players_input), group=-1)
    app.add_handler(build_registration_handler())
    app.add_handler(build_settings_handler())
    app.add_handler(build_quest_handler())
    app.add_handler(build_quest_result_handler())
    app.add_handler(build_upload_gif_handler())
    app.add_handler(build_add_card_handler())
    app.add_handler(build_admin_panel_handler())
    app.add_handler(build_commit_add_handler())

    app.add_handler(CallbackQueryHandler(handle_vote, pattern=r"^vote_(yes|no):\d+$"))
    app.add_handler(CallbackQueryHandler(show_join_guild_intro, pattern=r"^join_guild_intro$"))
    app.add_handler(CallbackQueryHandler(open_profile_callback, pattern=r"^open_profile$"))
    app.add_handler(CallbackQueryHandler(players_callback, pattern=r"^adm_p:(list|search|card|msg|prem):\d+$"))
    app.add_handler(CallbackQueryHandler(review_callback, pattern=r"^adm_q:(ok|no):\d+$"))
    app.add_handler(CallbackQueryHandler(solo_mode_callback, pattern=r"^mode:solo$"))
    app.add_handler(CallbackQueryHandler(handle_support_cheer, pattern=r"^support_cheer:\d+:\d+$"))
    app.add_handler(CallbackQueryHandler(switch_guild_callback, pattern=r"^switch_guild:"))
    app.add_handler(CallbackQueryHandler(set_title_callback, pattern=r"^set_title:"))
    app.add_handler(CallbackQueryHandler(set_card_callback, pattern=r"^set_card:"))
    app.add_handler(CallbackQueryHandler(set_emoji_callback, pattern=r"^set_emoji:"))
    app.add_handler(CallbackQueryHandler(donate_callback, pattern=r"^donate:"))

    # Профиль — статистика/настройки/питомцы теперь инлайн-кнопками под самим профилем
    app.add_handler(CallbackQueryHandler(profile_stats_callback, pattern=r"^profile:stats$"))
    app.add_handler(CallbackQueryHandler(profile_pets_callback, pattern=r"^profile:pets$"))
    app.add_handler(CallbackQueryHandler(profile_referrals_callback, pattern=r"^profile:referrals$"))
    # profile:settings — точка входа в build_settings_handler(), см. settings.py

    # Гильдия — история/смена гильдии инлайн-кнопками под лидербордом
    app.add_handler(CallbackQueryHandler(guild_history_callback, pattern=r"^guild:history$"))
    app.add_handler(CallbackQueryHandler(guild_switch_callback, pattern=r"^guild:switch$"))
    app.add_handler(CallbackQueryHandler(show_leaderboard_menu, pattern=r"^menu:leaderboard$"))
    app.add_handler(CallbackQueryHandler(leaderboard_back_callback, pattern=r"^menu:leaderboard_back$"))
    app.add_handler(CallbackQueryHandler(global_leaderboard_callback, pattern=r"^global_lb:(xp|rep)$"))

    # Ежедневные обязательства
    app.add_handler(CallbackQueryHandler(commitment_open_callback, pattern=r"^commit_open:\d+$"))
    app.add_handler(CallbackQueryHandler(commitment_back_callback, pattern=r"^commit_back$"))
    app.add_handler(CallbackQueryHandler(commitment_delete_confirm_callback, pattern=r"^commit_del:\d+$"))
    app.add_handler(CallbackQueryHandler(commitment_delete_execute_callback, pattern=r"^commit_del_yes:\d+$"))
    app.add_handler(CallbackQueryHandler(commitment_answer_callback, pattern=r"^commit_ans:\d+:\d{4}-\d{2}-\d{2}:(yes|no|snooze)$"))

    # Главное меню (см. app/bot/keyboards/common.py — упрощённая раскладка)
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_MY_QUESTS")), my_quests))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_COMMITMENTS")), commitments_menu))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_GUILD")), show_leaderboard))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_PROFILE")), show_profile))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_SUPPORT")), donate_menu))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_HELP")), show_help))
    app.add_handler(MessageHandler(filters.Regex(menu_regex("MENU_LEADERBOARD")), show_leaderboard_menu))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, on_bot_added_to_group))
    app.add_handler(MessageHandler(filters.StatusUpdate.MIGRATE, on_chat_migrated))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_handler))

    for cmd, fn in [
        ("help", show_help), ("stats", show_stats), ("members", show_members),
        ("guild_info", guild_info), ("guild_stats", guild_stats),
        ("promote", promote_user), ("demote", demote_user),
        ("my_gifs", my_gifs), ("delete_gif", delete_gif),
        ("my_titles", my_titles), ("my_cards", my_cards),
        ("set_emoji", set_emoji), ("set_note", set_note),
        ("myid", my_id), ("join", join_guild_command), ("register_guild", register_guild_command),
        ("whois", whois), ("grant_premium", grant_premium), ("revoke_premium", revoke_premium),
        ("grant_guild_premium", grant_guild_premium_cmd),
        ("grant_title", grant_title_cmd), ("grant_card", grant_card_cmd),
        ("add_title", add_title_cmd), ("list_titles", list_titles_cmd), ("list_cards", list_cards_cmd),
        ("bot_stats", bot_stats), ("rewards_status", rewards_status), ("analytics", analytics_cmd),
        ("players", players_command), ("commitments", commitments_menu), ("history", show_history), ("leaderboard", show_leaderboard),
    ]:
        app.add_handler(CommandHandler(cmd, fn))

    app.add_handler(PreCheckoutQueryHandler(precheckout_handler))
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
