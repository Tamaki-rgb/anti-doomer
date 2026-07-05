"""
Меню настроек пользователя.
Смена имени героя, главной цели, языка.
"""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, CallbackQueryHandler, filters,
)
from db.session import get_session
from bot.services import user_service
from bot.locales import get_locale
from bot.locales import ru as default_t

# FSM состояния
SETTINGS_MENU = 70
CHANGE_NAME   = 71
CHANGE_GOAL   = 72
CHANGE_LANG   = 73


async def settings_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                default_t.NOT_REGISTERED, parse_mode="Markdown")
            return ConversationHandler.END
        t         = get_locale(user.language_code)
        hero_name = user.hero_name
        main_goal = user.main_goal
        lang      = user.language_code
    finally:
        db.close()

    lang_labels = {"ru": "🇷🇺 Русский", "en": "🇬🇧 English", "tr": "🇹🇷 Türkçe"}
    current_lang = lang_labels.get(lang, lang)

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✏️ Изменить имя героя",   callback_data="settings:name")],
        [InlineKeyboardButton("🎯 Изменить главную цель", callback_data="settings:goal")],
        [InlineKeyboardButton("🌍 Изменить язык",         callback_data="settings:lang")],
        [InlineKeyboardButton("❌ Закрыть",               callback_data="settings:close")],
    ])

    text = (
        f"⚙️ *Настройки*\n\n"
        f"🗡 Герой: *{hero_name}*\n"
        f"🎯 Цель: _{main_goal}_\n"
        f"🌍 Язык: {current_lang}\n\n"
        f"Что хочешь изменить?"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=keyboard)
    return SETTINGS_MENU


async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    action = query.data.split(":")[1]

    if action == "close":
        await query.edit_message_text("✅ Настройки закрыты.")
        return ConversationHandler.END

    elif action == "name":
        await query.edit_message_text(
            "✏️ *Введи новое имя героя:*\n\n"
            "_(или /cancel чтобы отменить)_",
            parse_mode="Markdown",
        )
        return CHANGE_NAME

    elif action == "goal":
        await query.edit_message_text(
            "🎯 *Введи новую главную цель:*\n\n"
            "_(Конкретно: «выпустить 100 Shorts»)_\n"
            "_(или /cancel чтобы отменить)_",
            parse_mode="Markdown",
        )
        return CHANGE_GOAL

    elif action == "lang":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🇷🇺 Русский", callback_data="setlang:ru")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="setlang:en")],
            [InlineKeyboardButton("🇹🇷 Türkçe",  callback_data="setlang:tr")],
            [InlineKeyboardButton("← Назад",     callback_data="setlang:back")],
        ])
        await query.edit_message_text(
            "🌍 *Выбери язык:*", parse_mode="Markdown", reply_markup=keyboard)
        return CHANGE_LANG

    return SETTINGS_MENU


async def change_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    new_name = update.message.text.strip()
    if len(new_name) > 100:
        await update.message.reply_text("❌ Имя слишком длинное (максимум 100 символов).")
        return CHANGE_NAME

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return ConversationHandler.END
        old_name     = user.hero_name
        user.hero_name = new_name
        db.commit()
        t = get_locale(user.language_code)
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ Имя героя изменено:\n*{old_name}* → *{new_name}*",
        parse_mode="Markdown",
    )
    return ConversationHandler.END


async def change_goal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    new_goal = update.message.text.strip()
    if len(new_goal) > 500:
        await update.message.reply_text("❌ Цель слишком длинная (максимум 500 символов).")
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
        f"✅ Главная цель обновлена:\n🎯 _{new_goal}_",
        parse_mode="Markdown",
    )
    return ConversationHandler.END


async def change_lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = query.data.split(":")[1]

    if lang == "back":
        # Возвращаемся в меню настроек
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ Изменить имя героя",   callback_data="settings:name")],
            [InlineKeyboardButton("🎯 Изменить главную цель", callback_data="settings:goal")],
            [InlineKeyboardButton("🌍 Изменить язык",         callback_data="settings:lang")],
            [InlineKeyboardButton("❌ Закрыть",               callback_data="settings:close")],
        ])
        await query.edit_message_text(
            "⚙️ *Настройки*\n\nЧто хочешь изменить?",
            parse_mode="Markdown", reply_markup=keyboard)
        return SETTINGS_MENU

    lang_labels = {"ru": "🇷🇺 Русский", "en": "🇬🇧 English", "tr": "🇹🇷 Türkçe"}

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return ConversationHandler.END
        user.language_code = lang
        db.commit()
    finally:
        db.close()

    await query.edit_message_text(
        f"✅ Язык изменён на {lang_labels.get(lang, lang)}",
        parse_mode="Markdown",
    )
    return ConversationHandler.END


async def cancel_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("❌ Изменения отменены.")
    return ConversationHandler.END


def build_settings_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^⚙️ Настройки$"), settings_menu),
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
