from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from app.bot.locales import en as default_t
from app.bot.locales import get_locale
from app.db.session import session_scope
from app.domain.enums import GuildRole
from app.services import guild_service, rewards_service, user_service


async def show_join_guild_intro(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query:
        await query.answer()
        target_message = query.message
    else:
        target_message = update.message

    t = get_locale("en")
    if getattr(update, "effective_user", None):
        with session_scope() as db:
            user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
            if user:
                t = get_locale(user.language_code)

    # НАЙДЕННЫЙ БАГ: кнопка вела на callback "join_guild_intro", который
    # вызывал эту же функцию заново — то есть просто повторял ту же
    # инструкцию по кругу и никак не помогал добавить бота в группу.
    # Telegram поддерживает диплинк ?startgroup=true — он открывает
    # нативный выбор группы пользователя одним тапом, без ручного поиска
    # бота. context.bot.username — закешированное значение из get_me(),
    # без сетевого запроса.
    bot_username = context.bot.username
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.JOIN_GUILD_ADD_BOT_BUTTON, url=f"https://t.me/{bot_username}?startgroup=true")],
    ])
    if target_message:
        await target_message.reply_text(t.JOIN_GUILD_INSTRUCTIONS, parse_mode="Markdown", reply_markup=keyboard)


async def on_bot_added_to_group(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    new_members = update.message.new_chat_members or []
    if not any(m.id == context.bot.id for m in new_members):
        return
    await _register_guild(update, context)


async def register_guild_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat.type == "private":
        await update.message.reply_text(default_t.GUILD_CMD_GROUP_ONLY)
        return
    await _register_guild(update, context)


async def _register_guild(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    with session_scope() as db:
        existing = guild_service.get_guild_by_chat_id(db, chat.id)
        if existing:
            await update.message.reply_text(
                default_t.GUILD_ALREADY_EXISTS.format(title=existing.title), parse_mode="Markdown",
            )
            return
        title = chat.title or f"Guild {chat.id}"
        guild_service.create_guild(db, chat.id, title)

    bot_username = (await context.bot.get_me()).username
    await context.bot.send_message(
        chat_id=chat.id,
        text=default_t.GROUP_WELCOME_BOT.format(bot_username=bot_username),
        parse_mode="Markdown",
    )


async def join_guild_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/join — написать в группе, чтобы вступить в гильдию (и обновить active_guild_id, если уже состоишь)."""
    if update.effective_chat.type == "private":
        await update.message.reply_text(default_t.JOIN_CMD_GROUP_ONLY)
        return

    chat = update.effective_chat
    with session_scope() as db:
        guild = guild_service.get_guild_by_chat_id(db, chat.id)
        if not guild:
            await update.message.reply_text(default_t.GUILD_NOT_REGISTERED_YET)
            return

        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            bot_me = await context.bot.get_me()
            await update.message.reply_text(default_t.JOIN_NEED_PRIVATE_REGISTER.format(bot_username=bot_me.username))
            return

        existing = user_service.get_membership(db, user.id, guild.id)
        if existing:
            user_service.set_active_guild(db, user, guild.id)
            await update.message.reply_text(
                default_t.JOIN_ALREADY_MEMBER.format(hero_name=user.hero_name, guild_title=guild.title),
                parse_mode="Markdown",
            )
            return

        member_count = guild_service.get_member_count(db, guild.id)
        role = GuildRole.OWNER.value if member_count == 0 else GuildRole.MEMBER.value
        user_service.join_guild(db, user, guild, role=role)

        if not guild.owner_id and role == GuildRole.OWNER.value:
            guild.owner_id = user.id

        guild_service.log_event(db, guild.id, "new_member", user_id=user.id)
        rewards_service.check_early_bird(db, user.id, guild_service.get_member_count(db, guild.id))

        hero_name = user.hero_name
        main_goal = user.main_goal
        guild_title = guild.title
        guild_chat = guild.telegram_chat_id
        language_code = user.language_code

    await update.message.reply_text(
        default_t.JOIN_SUCCESS_GROUP.format(hero_name=hero_name, guild_title=guild_title), parse_mode="Markdown",
    )

    t = get_locale(language_code)
    keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(t.OPEN_PROFILE_BUTTON, callback_data="open_profile")]])
    await context.bot.send_message(
        chat_id=update.effective_user.id, text=t.WELCOME_TO_GUILD_MESSAGE,
        parse_mode="Markdown", reply_markup=keyboard,
    )

    await context.bot.send_message(
        chat_id=guild_chat,
        text=default_t.GROUP_NEW_MEMBER.format(hero_name=hero_name, main_goal=main_goal),
        parse_mode="Markdown",
    )
