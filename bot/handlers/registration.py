from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, CallbackQueryHandler, filters,
)
from db.session import get_session
from bot.services import user_service, guild_service
from bot.locales import get_locale
from bot.locales import ru as default_t

CHOOSE_LANG, HERO_NAME, MOTIVATION, GOAL, CHOOSE_GUILD = range(5)


def main_menu_keyboard():
    return ReplyKeyboardMarkup(
        [["📜 Новый квест", "🗡 Мои квесты"],
         ["🏆 Лидеры", "📖 История гильдии"],
         ["👤 Профиль", "⚔️ Сменить гильдию"],
         ["💎 Поддержать", "❓ Помощь"],
         ["⚙️ Настройки"]],
        resize_keyboard=True,
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.effective_chat.type != "private":
        return ConversationHandler.END

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if user:
            hero_name_existing = user.hero_name
        else:
            hero_name_existing = None
    finally:
        db.close()

    if hero_name_existing:
        await update.message.reply_text(
            f"⚔️ Ты уже зарегистрирован, *{hero_name_existing}*!\n\nИспользуй меню ниже.",
            parse_mode="Markdown", reply_markup=main_menu_keyboard(),
        )
        return ConversationHandler.END

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang:ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang:en")],
        [InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang:tr")],
    ])
    await update.message.reply_text(
        default_t.CHOOSE_LANGUAGE,
        parse_mode="Markdown",
        reply_markup=keyboard,
    )
    return CHOOSE_LANG


async def got_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = query.data.split(":")[1]
    context.user_data["language_code"] = lang
    t = get_locale(lang)
    await query.edit_message_text(t.LANGUAGE_SET)
    await context.bot.send_message(
        chat_id=query.from_user.id,
        text=t.WELCOME_PRIVATE,
        parse_mode="Markdown",
    )
    return HERO_NAME


async def got_hero_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["hero_name"] = update.message.text.strip()
    t = get_locale(context.user_data.get("language_code", "ru"))
    await update.message.reply_text(t.ASK_MOTIVATION, parse_mode="Markdown")
    return MOTIVATION


async def got_motivation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["motivation"] = update.message.text.strip()
    t = get_locale(context.user_data.get("language_code", "ru"))
    await update.message.reply_text(t.ASK_GOAL, parse_mode="Markdown")
    return GOAL


async def got_goal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["main_goal"] = update.message.text.strip()
    lang = context.user_data.get("language_code", "ru")
    t = get_locale(lang)

    # ВАЖНО: извлекаем все значения ДО закрытия сессии,
    # иначе обращение к user.hero_name после db.close() падает с ошибкой
    hero_name_out = None
    main_goal_out = None
    guilds_data   = []

    try:
        db = get_session()
        try:
            user = user_service.create_user(
                db=db, telegram_user_id=update.effective_user.id,
                hero_name=context.user_data["hero_name"],
                motivation=context.user_data["motivation"],
                main_goal=context.user_data["main_goal"],
            )
            user.language_code = lang
            db.commit()
            db.refresh(user)

            hero_name_out = user.hero_name
            main_goal_out = user.main_goal

            guilds = guild_service.get_all_guilds(db)
            guilds_data = [(g.id, g.title) for g in guilds]
        finally:
            db.close()
    except Exception as e:
        # Если что-то пошло не так — пользователь не должен зависать молча
        await update.message.reply_text(
            "⚠️ Произошла ошибка при регистрации. Попробуй ещё раз: /start\n\n"
            f"_Техническая информация: {type(e).__name__}_",
            parse_mode="Markdown",
        )
        return ConversationHandler.END

    if not guilds_data:
        await update.message.reply_text(
            t.REGISTRATION_DONE.format(hero_name=hero_name_out, main_goal=main_goal_out),
            parse_mode="Markdown",
        )
        await update.message.reply_text(t.NO_GUILDS_AVAILABLE, parse_mode="Markdown")
        return ConversationHandler.END

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(title, callback_data=f"join_guild:{gid}")]
        for gid, title in guilds_data
    ])
    await update.message.reply_text(
        t.REGISTRATION_DONE.format(hero_name=hero_name_out, main_goal=main_goal_out),
        parse_mode="Markdown", reply_markup=keyboard,
    )
    return CHOOSE_GUILD


async def choose_guild(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    guild_id = int(query.data.split(":")[1])

    guild_title_out  = None
    hero_name_out    = None
    lang_out         = "ru"
    onboarding_done  = 1

    try:
        db = get_session()
        try:
            user  = user_service.get_user_by_telegram_id(db, query.from_user.id)
            guild = guild_service.get_guild_by_id(db, guild_id)
            t = get_locale(user.language_code if user else "ru")

            if not user or not guild:
                await query.edit_message_text(t.ERROR_GENERIC)
                return ConversationHandler.END

            member_count = guild_service.get_member_count(db, guild.id)
            role = "OWNER" if member_count == 0 else "MEMBER"
            user_service.join_guild(db, user, guild, role=role)

            if not guild.owner_id and role == "OWNER":
                guild.owner_id = user.id
                db.commit()

            guild_service.log_event(db, guild.id, "new_member", user_id=user.id)

            hero_name_out   = user.hero_name
            main_goal_user  = user.main_goal
            guild_title_out = guild.title
            guild_chat_id   = guild.telegram_chat_id
            lang_out        = user.language_code
            onboarding_done = user.onboarding_done

            await context.bot.send_message(
                chat_id=guild_chat_id,
                text=t.GROUP_NEW_MEMBER.format(
                    hero_name=hero_name_out, main_goal=main_goal_user),
                parse_mode="Markdown",
            )
        finally:
            db.close()
    except Exception as e:
        await query.edit_message_text(
            f"⚠️ Ошибка при вступлении в гильдию. Попробуй /start ещё раз.\n\n"
            f"_{type(e).__name__}_",
            parse_mode="Markdown",
        )
        return ConversationHandler.END

    t = get_locale(lang_out)
    await query.edit_message_text(
        t.GUILD_JOINED.format(guild_title=guild_title_out), parse_mode="Markdown"
    )
    await context.bot.send_message(
        chat_id=query.from_user.id, text="—",
        reply_markup=main_menu_keyboard(),
    )

    if not onboarding_done:
        from bot.handlers.onboarding import send_onboarding, mark_onboarding_done
        await send_onboarding(context.bot, query.from_user.id, hero_name_out, lang_out)
        db2 = get_session()
        try:
            u = user_service.get_user_by_telegram_id(db2, query.from_user.id)
            await mark_onboarding_done(db2, u)
        finally:
            db2.close()

    return ConversationHandler.END


async def switch_guild(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(default_t.NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        memberships = user_service.get_user_guilds(db, user)
        if not memberships:
            await update.message.reply_text(t.NOT_IN_GUILD, parse_mode="Markdown")
            return
        guilds_data = [(m.guild_id, m.guild.title) for m in memberships]
    finally:
        db.close()

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(title, callback_data=f"switch_guild:{gid}")]
        for gid, title in guilds_data
    ])
    await update.message.reply_text(
        t.SELECT_ACTIVE_GUILD, parse_mode="Markdown", reply_markup=keyboard)


async def switch_guild_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    guild_id = int(query.data.split(":")[1])

    db = get_session()
    try:
        user  = user_service.get_user_by_telegram_id(db, query.from_user.id)
        guild = guild_service.get_guild_by_id(db, guild_id)
        t = get_locale(user.language_code if user else "ru")
        if not user or not guild:
            await query.edit_message_text(t.ERROR_GENERIC)
            return
        guild_title_out = guild.title
        user_service.set_active_guild(db, user, guild_id)
    finally:
        db.close()

    await query.edit_message_text(
        t.ACTIVE_GUILD_SET.format(title=guild_title_out), parse_mode="Markdown"
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Регистрация отменена. Напиши /start")
    return ConversationHandler.END


def build_registration_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSE_LANG:  [CallbackQueryHandler(got_language, pattern=r"^lang:")],
            HERO_NAME:    [MessageHandler(filters.TEXT & ~filters.COMMAND, got_hero_name)],
            MOTIVATION:   [MessageHandler(filters.TEXT & ~filters.COMMAND, got_motivation)],
            GOAL:         [MessageHandler(filters.TEXT & ~filters.COMMAND, got_goal)],
            CHOOSE_GUILD: [CallbackQueryHandler(choose_guild, pattern=r"^join_guild:")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )
