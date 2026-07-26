from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes,
    ConversationHandler, MessageHandler, filters,
)

from app.bot.locales import en as default_t
from app.bot.locales import get_locale, menu_regex
from app.db.session import session_scope
from app.services import user_service

SETTINGS_MENU, CHANGE_NAME, CHANGE_GOAL, CHANGE_LANG = range(70, 74)

LANG_LABELS = {
    "ru": "🇷🇺 Русский", "en": "🇬🇧 English", "tr": "🇹🇷 Türkçe",
    "kk": "🇰🇿 Қазақша", "es": "🇪🇸 Español",
}


def _settings_keyboard(t) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t.SETTINGS_BTN_NAME, callback_data="settings:name")],
        [InlineKeyboardButton(t.SETTINGS_BTN_GOAL, callback_data="settings:goal")],
        [InlineKeyboardButton(t.SETTINGS_BTN_LANG, callback_data="settings:lang")],
        [InlineKeyboardButton(t.SETTINGS_BTN_CLOSE, callback_data="settings:close")],
    ])


async def settings_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if query:
        await query.answer()
    target = query.message if query else update.message

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await target.reply_text(default_t.NOT_REGISTERED, parse_mode="Markdown")
            return ConversationHandler.END
        hero_name, main_goal, lang = user.hero_name, user.main_goal, user.language_code

    t = get_locale(lang)
    current_lang = LANG_LABELS.get(lang, lang)
    await target.reply_text(
        t.SETTINGS_MENU_TEXT.format(hero_name=hero_name, main_goal=main_goal, lang_label=current_lang),
        parse_mode="Markdown", reply_markup=_settings_keyboard(t),
    )
    return SETTINGS_MENU


async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    action = query.data.split(":")[1]

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")

    if action == "close":
        await query.edit_message_text(t.SETTINGS_CLOSED)
        return ConversationHandler.END
    if action == "name":
        await query.edit_message_text(t.SETTINGS_ASK_NAME, parse_mode="Markdown")
        return CHANGE_NAME
    if action == "goal":
        await query.edit_message_text(t.SETTINGS_ASK_GOAL, parse_mode="Markdown")
        return CHANGE_GOAL
    if action == "lang":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(LANG_LABELS["ru"], callback_data="setlang:ru")],
            [InlineKeyboardButton(LANG_LABELS["en"], callback_data="setlang:en")],
            [InlineKeyboardButton(LANG_LABELS["tr"], callback_data="setlang:tr")],
            [InlineKeyboardButton(LANG_LABELS["kk"], callback_data="setlang:kk")],
            [InlineKeyboardButton(LANG_LABELS["es"], callback_data="setlang:es")],
            [InlineKeyboardButton(t.SETTINGS_BACK, callback_data="setlang:back")],
        ])
        await query.edit_message_text(t.SETTINGS_ASK_LANG, parse_mode="Markdown", reply_markup=keyboard)
        return CHANGE_LANG

    return SETTINGS_MENU


async def change_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    new_name = update.message.text.strip()

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return ConversationHandler.END
        t = get_locale(user.language_code)

        if len(new_name) > 100:
            await update.message.reply_text(t.SETTINGS_NAME_TOO_LONG, reply_markup=_settings_keyboard(t))
            return CHANGE_NAME

        old_name = user.hero_name
        user_service.update_hero_name(db, user, new_name)

    await update.message.reply_text(
        t.SETTINGS_NAME_CHANGED.format(old_name=old_name, new_name=new_name), parse_mode="Markdown",
    )
    return ConversationHandler.END


async def change_goal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    new_goal = update.message.text.strip()

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return ConversationHandler.END
        t = get_locale(user.language_code)

        if len(new_goal) > 500:
            await update.message.reply_text(t.SETTINGS_GOAL_TOO_LONG)
            return CHANGE_GOAL

        user_service.update_main_goal(db, user, new_goal)

    await update.message.reply_text(t.SETTINGS_GOAL_CHANGED.format(new_goal=new_goal), parse_mode="Markdown")
    return ConversationHandler.END


async def change_lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = query.data.split(":")[1]

    if lang == "back":
        with session_scope() as db:
            user = user_service.get_user_by_telegram_id(db, query.from_user.id)
            current_t = get_locale(user.language_code if user else "en")
            hero_name = user.hero_name if user else ""
            main_goal = user.main_goal if user else ""
            lang_label = LANG_LABELS.get(user.language_code if user else "en", "")
        await query.edit_message_text(
            current_t.SETTINGS_MENU_TEXT.format(hero_name=hero_name, main_goal=main_goal, lang_label=lang_label),
            parse_mode="Markdown", reply_markup=_settings_keyboard(current_t),
        )
        return SETTINGS_MENU

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return ConversationHandler.END
        user_service.update_language(db, user, lang)

    new_t = get_locale(lang)
    await query.edit_message_text(
        new_t.SETTINGS_LANG_CHANGED.format(lang_label=LANG_LABELS.get(lang, lang)), parse_mode="Markdown",
    )
    return ConversationHandler.END


async def cancel_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t = get_locale(user.language_code if user else "en")
    await update.message.reply_text(t.SETTINGS_CANCELLED)
    return ConversationHandler.END


def build_settings_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex(menu_regex("MENU_SETTINGS")), settings_menu),
            CommandHandler("settings", settings_menu),
            CallbackQueryHandler(settings_menu, pattern=r"^profile:settings$"),
        ],
        states={
            SETTINGS_MENU: [CallbackQueryHandler(settings_callback, pattern=r"^settings:")],
            CHANGE_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, change_name)],
            CHANGE_GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, change_goal)],
            CHANGE_LANG: [CallbackQueryHandler(change_lang_callback, pattern=r"^setlang:")],
        },
        fallbacks=[CommandHandler("cancel", cancel_settings)],
        per_message=False,
    )
