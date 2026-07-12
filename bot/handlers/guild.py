from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler
from db.session import get_session
from bot.services import guild_service, user_service
from bot.locales import ru as default_t, get_locale


async def show_join_guild_intro(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query:
        await query.answer()
        target_message = query.message
    else:
        target_message = update.message

    t = get_locale("ru")
    if getattr(update, "effective_user", None):
        db = get_session()
        try:
            user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
            if user:
                t = get_locale(user.language_code)
        finally:
            db.close()

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.JOIN_GUILD_BUTTON, callback_data="join_guild_intro")],
    ])
    if target_message:
        await target_message.reply_text(t.JOIN_GUILD_INSTRUCTIONS, parse_mode="Markdown", reply_markup=keyboard)


async def on_bot_added_to_group(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    new_members = update.message.new_chat_members or []
    if not any(m.id == context.bot.id for m in new_members):
        return
    await _register_guild(update, context)


async def register_guild_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat.type == "private":
        await update.message.reply_text("Эту команду нужно написать в группе.")
        return
    await _register_guild(update, context)


async def _register_guild(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    db   = get_session()
    try:
        existing = guild_service.get_guild_by_chat_id(db, chat.id)
        if existing:
            await update.message.reply_text(
                default_t.GUILD_ALREADY_EXISTS.format(title=existing.title),
                parse_mode="Markdown")
            return
        title = chat.title or f"Guild {chat.id}"
        guild_service.create_guild(db, chat.id, title)
    finally:
        db.close()

    bot_username = (await context.bot.get_me()).username
    await context.bot.send_message(
        chat_id=chat.id,
        text=default_t.GROUP_WELCOME_BOT.format(bot_username=bot_username),
        parse_mode="Markdown")


async def join_guild_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    /join — написать в группе чтобы вступить в гильдию.
    Решает проблему когда пользователь в чате но не в memberships.
    Также обновляет active_guild_id.
    """
    if update.effective_chat.type == "private":
        await update.message.reply_text(
            "Эту команду нужно написать в группе-гильдии.")
        return

    chat = update.effective_chat
    db   = get_session()
    try:
        guild = guild_service.get_guild_by_chat_id(db, chat.id)
        if not guild:
            await update.message.reply_text(
                "⚔️ Эта группа ещё не зарегистрирована.\n"
                "Напиши /register_guild")
            return

        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            bot_me = await context.bot.get_me()
            await update.message.reply_text(
                f"⚔️ Сначала зарегистрируйся у бота в личке!\n"
                f"Открой @{bot_me.username} и напиши /start")
            return

        existing = user_service.get_membership(db, user.id, guild.id)
        if existing:
            user_service.set_active_guild(db, user, guild.id)
            await update.message.reply_text(
                f"⚔️ *{user.hero_name}*, ты уже в гильдии «{guild.title}»!\n"
                f"Активная гильдия обновлена ✅",
                parse_mode="Markdown")
            return

        member_count = guild_service.get_member_count(db, guild.id)
        role         = "OWNER" if member_count == 0 else "MEMBER"
        user_service.join_guild(db, user, guild, role=role)

        if not guild.owner_id and role == "OWNER":
            guild.owner_id = user.id
            db.commit()

        guild_service.log_event(db, guild.id, "new_member", user_id=user.id)

        # Проверяем early_bird
        from bot.services.auto_rewards import check_early_bird
        check_early_bird(db, user.id, guild.id)

        hero_name  = user.hero_name
        main_goal  = user.main_goal
        guild_title = guild.title
        guild_chat  = guild.telegram_chat_id
    finally:
        db.close()

    await update.message.reply_text(
        f"⚔️ *{hero_name}* вступил в гильдию «{guild_title}»! ✅",
        parse_mode="Markdown")

    t = get_locale(user.language_code)
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.OPEN_PROFILE_BUTTON, callback_data="open_profile")],
    ])
    await context.bot.send_message(
        chat_id=update.effective_user.id,
        text=t.WELCOME_TO_GUILD_MESSAGE,
        parse_mode="Markdown",
        reply_markup=keyboard)

    await context.bot.send_message(
        chat_id=guild_chat,
        text=default_t.GROUP_NEW_MEMBER.format(
            hero_name=hero_name, main_goal=main_goal),
        parse_mode="Markdown")
