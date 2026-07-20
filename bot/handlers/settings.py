from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, CallbackQueryHandler, filters,
)
from db.session import get_session
from bot.services import user_service
from bot.locales import get_locale, menu_regex
from bot.locales import en as default_t

SETTINGS_MENU = 70
CHANGE_NAME   = 71
CHANGE_GOAL   = 72
CHANGE_LANG   = 73

LANG_LABELS = {"ru": "🇷🇺 Русский", "en": "🇬🇧 English",
               "tr": "🇹🇷 Türkçe",   "kk": "🇰🇿 Қазақша",
               "es": "🇪🇸 Español"}


def _settings_keyboard(t):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t.SETTINGS_BTN_NAME, callback_data="settings:name")],
        [InlineKeyboardButton(t.SETTINGS_BTN_GOAL, callback_data="settings:goal")],
        [InlineKeyboardButton(t.SETTINGS_BTN_LANG, callback_data="settings:lang")],
        [InlineKeyboardButton(t.SETTINGS_BTN_CLOSE, callback_data="settings:close")],
    ])


async def settings_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                default_t.NOT_REGISTERED, parse_mode="Markdown")
            return ConversationHandler.END
        hero_name = user.hero_name
        main_goal = user.main_goal
        lang      = user.language_code
    finally:
        db.close()

    t = get_locale(lang)
    current_lang = LANG_LABELS.get(lang, lang)

    await update.message.reply_text(
        t.SETTINGS_MENU_TEXT.format(
            hero_name=hero_name, main_goal=main_goal, lang_label=current_lang),
        parse_mode="Markdown",
        reply_markup=_settings_keyboard(t),
    )
    return SETTINGS_MENU


async def settings_callback(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query  = update.callback_query
    await query.answer()
    action = query.data.split(":")[1]

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
    finally:
        db.close()

    if action == "close":
        await query.edit_message_text(t.SETTINGS_CLOSED)
        return ConversationHandler.END

    elif action == "name":
        await query.edit_message_text(t.SETTINGS_ASK_NAME, parse_mode="Markdown")
        return CHANGE_NAME

    elif action == "goal":
        await query.edit_message_text(t.SETTINGS_ASK_GOAL, parse_mode="Markdown")
        return CHANGE_GOAL

    elif action == "lang":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(LANG_LABELS["ru"], callback_data="setlang:ru")],
            [InlineKeyboardButton(LANG_LABELS["en"], callback_data="setlang:en")],
            [InlineKeyboardButton(LANG_LABELS["tr"], callback_data="setlang:tr")],
            [InlineKeyboardButton(LANG_LABELS["kk"], callback_data="setlang:kk")],
            [InlineKeyboardButton(LANG_LABELS["es"], callback_data="setlang:es")],
            [InlineKeyboardButton(t.SETTINGS_BACK,   callback_data="setlang:back")],
        ])
        await query.edit_message_text(
            t.SETTINGS_ASK_LANG, parse_mode="Markdown",
            reply_markup=keyboard)
        return CHANGE_LANG

    return SETTINGS_MENU


async def change_name(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t = get_locale(user.language_code if user else "en")
    finally:
        db.close()

    new_name = update.message.text.strip()
    if len(new_name) > 100:
        await update.message.reply_text(
            t.SETTINGS_NAME_TOO_LONG, reply_markup=_settings_keyboard(t))
        return CHANGE_NAME

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return ConversationHandler.END
        old_name       = user.hero_name
        user.hero_name = new_name
        db.commit()
    finally:
        db.close()

    await update.message.reply_text(
        t.SETTINGS_NAME_CHANGED.format(old_name=old_name, new_name=new_name),
        parse_mode="Markdown")
    return ConversationHandler.END


async def change_goal(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t = get_locale(user.language_code if user else "en")
    finally:
        db.close()

    new_goal = update.message.text.strip()
    if len(new_goal) > 500:
        await update.message.reply_text(t.SETTINGS_GOAL_TOO_LONG)
        return CHANGE_GOAL

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return ConversationHandler.END
        user.main_goal = new_goal
        db.commit()
    finally:
        db.close()

    await update.message.reply_text(
        t.SETTINGS_GOAL_CHANGED.format(new_goal=new_goal),
        parse_mode="Markdown")
    return ConversationHandler.END


async def change_lang_callback(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang  = query.data.split(":")[1]

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        current_t = get_locale(user.language_code if user else "en")
    finally:
        db.close()

    if lang == "back":
        await query.edit_message_text(
            current_t.SETTINGS_MENU_TEXT.format(
                hero_name=user.hero_name if user else "",
                main_goal=user.main_goal if user else "",
                lang_label=LANG_LABELS.get(user.language_code if user else "en", "")),
            parse_mode="Markdown", reply_markup=_settings_keyboard(current_t))
        return SETTINGS_MENU

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return ConversationHandler.END
        user.language_code = lang
        db.commit()
    finally:
        db.close()

    new_t = get_locale(lang)
    await query.edit_message_text(
        new_t.SETTINGS_LANG_CHANGED.format(lang_label=LANG_LABELS.get(lang, lang)),
        parse_mode="Markdown")
    return ConversationHandler.END


async def cancel_settings(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t = get_locale(user.language_code if user else "en")
    finally:
        db.close()
    await update.message.reply_text(t.SETTINGS_CANCELLED)
    return ConversationHandler.END


def build_settings_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex(menu_regex("MENU_SETTINGS")), settings_menu),
            CommandHandler("settings", settings_menu),
        ],
        states={
            SETTINGS_MENU: [
                CallbackQueryHandler(settings_callback, pattern=r"^settings:"),
            ],
            CHANGE_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, change_name),
            ],
            CHANGE_GOAL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, change_goal),
            ],
            CHANGE_LANG: [
                CallbackQueryHandler(change_lang_callback, pattern=r"^setlang:"),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_settings)],
        per_message=False,
    )
