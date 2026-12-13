from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from app.bot.keyboards.common import main_menu_keyboard
from app.bot.locales import en as default_t
from app.bot.locales import get_locale
from app.bot.texts import tx
from app.config import OFFICIAL_GUILD_LINK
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

    lang, guilds = "en", []
    if getattr(update, "effective_user", None):
        with session_scope() as db:
            user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
            if user:
                lang = user.language_code
                guilds = [(x.id, x.title) for x in guild_service.get_guilds_for_user(db, user.id)]

    if target_message:
        await target_message.reply_text(tx(lang, "CHOOSE_MODE"), reply_markup=mode_keyboard(lang, context.bot.username, guilds, "switch_guild"))


def mode_keyboard(lang: str, bot_username: str, guilds: list | None = None,
                  prefix: str = "join_guild") -> InlineKeyboardMarkup:
    """Выбор: свои гильдии, официальная, своя группа (?startgroup=true) или соло."""
    t = get_locale(lang)
    rows = [[InlineKeyboardButton(title, callback_data=f"{prefix}:{gid}")] for gid, title in (guilds or [])]
    rows += [
        [InlineKeyboardButton(tx(lang, "BTN_OFFICIAL"), url=OFFICIAL_GUILD_LINK)],
        [InlineKeyboardButton(t.JOIN_GUILD_ADD_BOT_BUTTON, url=f"https://t.me/{bot_username}?startgroup=true")],
        [InlineKeyboardButton(tx(lang, "BTN_SOLO"), callback_data="mode:solo")],
    ]
    return InlineKeyboardMarkup(rows)


async def solo_mode_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return
        lang = user.language_code
        user.active_guild_id = None
        user.onboarding_done = True
    t = get_locale(lang)
    await context.bot.send_message(query.from_user.id, tx(lang, "SOLO_ON"), reply_markup=main_menu_keyboard(t))
    await context.bot.send_message(
        query.from_user.id, t.NO_ACTIVE_QUESTS, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(t.CREATE_QUEST_BTN, callback_data="menu:new_quest")]]),
    )


def _auto_join(chat_id: int, telegram_user_id: int) -> tuple[str, str] | None:
    """Зачисляет зарегистрированного игрока в гильдию чата. Возвращает (язык, название)."""
    with session_scope() as db:
        guild = guild_service.get_guild_by_chat_id(db, chat_id)
        user = user_service.get_user_by_telegram_id(db, telegram_user_id)
        if not guild or not user or user_service.get_membership(db, user.id, guild.id):
            return None
        role = GuildRole.OWNER.value if guild_service.get_member_count(db, guild.id) == 0 else GuildRole.MEMBER.value
        user_service.join_guild(db, user, guild, role=role)
        if not guild.owner_id and role == GuildRole.OWNER.value:
            guild.owner_id = user.id
        guild_service.log_event(db, guild.id, "new_member", user_id=user.id)
        rewards_service.check_early_bird(db, user.id, guild_service.get_member_count(db, guild.id))
        return user.language_code, guild.title


async def on_bot_added_to_group(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    new_members = update.message.new_chat_members or []
    if any(m.id == context.bot.id for m in new_members):
        await _register_guild(update, context)
        new_members = [update.message.from_user]  # тот, кто добавил бота

    for member in new_members:
        if member.is_bot:
            continue
        joined = _auto_join(update.effective_chat.id, member.id)
        if joined:
            lang, title = joined
            t = get_locale(lang)
            try:
                await context.bot.send_message(
                    member.id, t.GUILD_JOINED.format(guild_title=title),
                    parse_mode="Markdown", reply_markup=main_menu_keyboard(t),
                )
            except Exception:
                pass  # игрок заблокировал бота


async def on_chat_migrated(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Группа стала супергруппой — Telegram меняет chat_id, переносим гильдию."""
    old_id, new_id = update.message.chat.id, update.message.migrate_to_chat_id
    if not new_id:
        return
    with session_scope() as db:
        guild = guild_service.get_guild_by_chat_id(db, old_id)
        if guild and not guild_service.get_guild_by_chat_id(db, new_id):
            guild.telegram_chat_id = new_id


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
        title = (chat.title or "").translate(str.maketrans("", "", "*_`[]")).strip() or f"Guild {chat.id}"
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
