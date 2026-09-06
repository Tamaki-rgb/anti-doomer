"""
Регистрация нового героя + выбор гильдии.

Отличия от оригинала:
- `get_session()`/`db.close()` заменены на `with session_scope() as db`
  (автоматический commit/rollback, см. app/db/session.py).
- early_bird проверяется через `rewards_service.check_early_bird` (было —
  прямой импорт `bot.services.auto_rewards.check_early_bird` внутри функции).
- `db.refresh(user)` больше не нужен: `expire_on_commit=False` в сессии
  делает атрибуты объекта читаемыми и после выхода из `with`-блока.
"""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes,
    ConversationHandler, MessageHandler, filters,
)

from app.bot.keyboards.common import main_menu_keyboard
from app.bot.locales import en as default_t
from app.bot.locales import get_locale
from app.db.session import session_scope
from app.domain.enums import GuildRole
from app.services import guild_service, rewards_service, user_service

CHOOSE_LANG, HERO_NAME, MOTIVATION, GOAL, CHOOSE_GUILD = range(5)

# НАЙДЕННЫЙ БАГ (аудит по запросу пользователя): hero_name и main_goal
# подставляются БЕЗ экранирования в Markdown-форматированные сообщения по
# всему боту (лидерборд, объявления в гильдии, ответы админ-команд,
# REGISTRATION_DONE и т.д. — везде вида "*{hero_name}*" / "_{main_goal}_").
# Без очистки пользователь мог ввести имя/цель с символами *_`[] и сломать
# отправку ЛЮБОГО такого сообщения (telegram.error.BadRequest: can't parse
# entities) — не только у себя, а и у тех, кому это сообщение адресовано
# (например, объявление в гильдии всем участникам). Чистим на входе один раз,
# а не экранируем в каждом месте использования — иначе один забытый f-string
# где-то в будущем воспроизведёт баг снова.
MAX_FREE_TEXT_LENGTH = 40
_MARKDOWN_BREAKING_CHARS = str.maketrans("", "", "*_`[]")


def _sanitize_free_text(raw: str) -> str:
    return raw.translate(_MARKDOWN_BREAKING_CHARS).strip()[:MAX_FREE_TEXT_LENGTH]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.effective_chat.type != "private":
        return ConversationHandler.END

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if user:
            t = get_locale(user.language_code)
            await update.message.reply_text(
                t.ALREADY_REGISTERED.format(hero_name=user.hero_name),
                parse_mode="Markdown", reply_markup=main_menu_keyboard(t),
            )
            return ConversationHandler.END

        # Рефералка: /start ref_<user_id> — см. profile.py::show_referral_info
        # за генерацией ссылки. Валидируем сразу (реферер должен существовать
        # и не быть самим собой — второе тут неважно, т.к. это ещё
        # незарегистрированный пользователь), чтобы в БД не улетел мусорный id.
        referred_by_user_id = None
        if context.args:
            payload = context.args[0]
            if payload.startswith("ref_"):
                try:
                    candidate_id = int(payload.removeprefix("ref_"))
                except ValueError:
                    candidate_id = None
                if candidate_id is not None and user_service.get_user_by_id(db, candidate_id):
                    referred_by_user_id = candidate_id
        context.user_data["referred_by_user_id"] = referred_by_user_id

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang:ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang:en")],
        [InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang:tr")],
        [InlineKeyboardButton("🇰🇿 Қазақша", callback_data="lang:kk")],
        [InlineKeyboardButton("🇪🇸 Español", callback_data="lang:es")],
    ])
    await update.message.reply_text(
        default_t.CHOOSE_LANGUAGE, parse_mode="Markdown", reply_markup=keyboard,
    )
    return CHOOSE_LANG


async def got_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = query.data.split(":")[1]
    context.user_data["language_code"] = lang
    t = get_locale(lang)
    await query.edit_message_text(t.LANGUAGE_SET)
    await context.bot.send_message(chat_id=query.from_user.id, text=t.WELCOME_PRIVATE, parse_mode="Markdown")
    return HERO_NAME


async def got_hero_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    t = get_locale(context.user_data.get("language_code", "ru"))
    cleaned = _sanitize_free_text(update.message.text)
    if not cleaned:
        await update.message.reply_text(t.FREE_TEXT_INVALID, parse_mode="Markdown")
        return HERO_NAME
    context.user_data["hero_name"] = cleaned
    await update.message.reply_text(t.ASK_MOTIVATION, parse_mode="Markdown")
    return MOTIVATION


async def got_motivation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    t = get_locale(context.user_data.get("language_code", "ru"))
    cleaned = _sanitize_free_text(update.message.text)
    if not cleaned:
        await update.message.reply_text(t.FREE_TEXT_INVALID, parse_mode="Markdown")
        return MOTIVATION
    context.user_data["motivation"] = cleaned
    await update.message.reply_text(t.ASK_GOAL, parse_mode="Markdown")
    return GOAL


async def got_goal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    lang = context.user_data.get("language_code", "ru")
    t = get_locale(lang)
    cleaned = _sanitize_free_text(update.message.text)
    if not cleaned:
        await update.message.reply_text(t.FREE_TEXT_INVALID, parse_mode="Markdown")
        return GOAL
    context.user_data["main_goal"] = cleaned

    try:
        with session_scope() as db:
            user = user_service.create_user(
                db=db,
                telegram_user_id=update.effective_user.id,
                hero_name=context.user_data["hero_name"],
                motivation=context.user_data["motivation"],
                main_goal=context.user_data["main_goal"],
                language_code=lang,
                referred_by_user_id=context.user_data.get("referred_by_user_id"),
            )
            hero_name_out = user.hero_name
            main_goal_out = user.main_goal
            guilds = guild_service.get_guilds_for_user(db, user.id)
            guilds_data = [(g.id, g.title) for g in guilds]
    except Exception as e:
        await update.message.reply_text(
            t.REGISTRATION_ERROR.format(error=type(e).__name__), parse_mode="Markdown",
        )
        return ConversationHandler.END

    if not guilds_data:
        await update.message.reply_text(
            t.REGISTRATION_DONE.format(hero_name=hero_name_out, main_goal=main_goal_out),
            parse_mode="Markdown",
        )
        # Та же диплинк-кнопка, что и в show_join_guild_intro (guild.py) —
        # раньше здесь был просто текст "попроси кого-нибудь добавить бота",
        # без единой кнопки, то есть буквально нечего было нажать.
        add_bot_keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                t.JOIN_GUILD_ADD_BOT_BUTTON,
                url=f"https://t.me/{context.bot.username}?startgroup=true",
            )],
        ])
        await update.message.reply_text(
            t.NO_GUILDS_AVAILABLE, parse_mode="Markdown", reply_markup=add_bot_keyboard,
        )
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
    lang_out = "ru"

    try:
        with session_scope() as db:
            user = user_service.get_user_by_telegram_id(db, query.from_user.id)
            guild = guild_service.get_guild_by_id(db, guild_id)
            t = get_locale(user.language_code if user else "ru")
            lang_out = user.language_code if user else "ru"

            if not user or not guild:
                await query.edit_message_text(t.ERROR_GENERIC)
                return ConversationHandler.END

            member_count = guild_service.get_member_count(db, guild.id)
            role = GuildRole.OWNER.value if member_count == 0 else GuildRole.MEMBER.value
            user_service.join_guild(db, user, guild, role=role)

            if not guild.owner_id and role == GuildRole.OWNER.value:
                guild.owner_id = user.id

            guild_service.log_event(db, guild.id, "new_member", user_id=user.id)
            rewards_service.check_early_bird(db, user.id, guild_service.get_member_count(db, guild.id))

            hero_name_out = user.hero_name
            main_goal_out = user.main_goal
            guild_title_out = guild.title
            guild_chat_id = guild.telegram_chat_id
            onboarding_done = user.onboarding_done
            telegram_user_id_out = query.from_user.id

            await context.bot.send_message(
                chat_id=guild_chat_id,
                text=t.GROUP_NEW_MEMBER.format(hero_name=hero_name_out, main_goal=main_goal_out),
                parse_mode="Markdown",
            )
    except Exception as e:
        err_t = get_locale(lang_out)
        await query.edit_message_text(err_t.JOIN_GUILD_ERROR.format(error=type(e).__name__), parse_mode="Markdown")
        return ConversationHandler.END

    t = get_locale(lang_out)
    await query.edit_message_text(t.GUILD_JOINED.format(guild_title=guild_title_out), parse_mode="Markdown")
    await context.bot.send_message(chat_id=telegram_user_id_out, text="—", reply_markup=main_menu_keyboard(t))

    if not onboarding_done:
        from app.bot.handlers.onboarding import mark_onboarding_done, send_onboarding
        await send_onboarding(context.bot, telegram_user_id_out, hero_name_out, lang_out)
        with session_scope() as db2:
            u = user_service.get_user_by_telegram_id(db2, telegram_user_id_out)
            mark_onboarding_done(db2, u)

    return ConversationHandler.END


async def switch_guild(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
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

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(title, callback_data=f"switch_guild:{gid}")]
        for gid, title in guilds_data
    ])
    await update.message.reply_text(t.SELECT_ACTIVE_GUILD, parse_mode="Markdown", reply_markup=keyboard)


async def switch_guild_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    guild_id = int(query.data.split(":")[1])

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        guild = guild_service.get_guild_by_id(db, guild_id)
        t = get_locale(user.language_code if user else "ru")
        if not user or not guild:
            await query.edit_message_text(t.ERROR_GENERIC)
            return
        guild_title = guild.title
        user_service.set_active_guild(db, user, guild_id)

    await query.edit_message_text(t.ACTIVE_GUILD_SET.format(title=guild_title), parse_mode="Markdown")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    lang = context.user_data.get("language_code", "ru")
    t = get_locale(lang)
    await update.message.reply_text(t.REGISTRATION_CANCELLED)
    return ConversationHandler.END


def build_registration_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSE_LANG: [CallbackQueryHandler(got_language, pattern=r"^lang:")],
            HERO_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_hero_name)],
            MOTIVATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_motivation)],
            GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_goal)],
            CHOOSE_GUILD: [CallbackQueryHandler(choose_guild, pattern=r"^join_guild:")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )
