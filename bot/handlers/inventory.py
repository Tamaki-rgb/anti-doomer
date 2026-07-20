"""
Инвентарь пользователя — титулы, карточки, Premium-косметика.
"""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler
from db.session import get_session
from bot.services import user_service
from bot.services.title_service import (
    get_user_titles, set_active_title, get_title_info,
    get_user_cards, set_active_card, get_card_info,
)
from bot.locales import get_locale

# Разрешённые кастомные emoji для Premium
ALLOWED_EMOJI = [
    "⚔️", "🗡️", "🛡️", "🏹", "🔥", "💫", "⭐", "🌙",
    "💎", "👁️", "🐉", "🦅", "🌊", "❄️", "🌿", "🌸",
    "🎭", "🎯", "🏆", "✨"
]


# ── /my_titles ───────────────────────────────────────────────

async def my_titles(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(get_locale("en").INV_NOT_REGISTERED_SHORT)
            return
        t = get_locale(user.language_code)
        titles = get_user_titles(db, user.id)
        if not titles:
            await update.message.reply_text(t.INV_TITLES_EMPTY, parse_mode="Markdown")
            return
        title_infos = []
        for ut in titles:
            info = get_title_info(db, ut.title_code)
            title_infos.append((ut, info))
    finally:
        db.close()

    text = t.INV_MY_TITLES_HEADER
    buttons = []
    for ut, info in title_infos:
        name = info.name if info else ut.title_code
        active_mark = " ✅" if ut.is_active else ""
        text += f"{'✅' if ut.is_active else '▸'} *{name}*{active_mark}\n"
        if not ut.is_active:
            buttons.append([InlineKeyboardButton(
                t.INV_SELECT_BTN.format(name=name),
                callback_data=f"set_title:{ut.title_code}"
            )])

    await update.message.reply_text(
        text, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons) if buttons else None,
    )


async def set_title_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    title_code = query.data.split(":")[1]

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        result = set_active_title(db, user.id, title_code)
        info   = get_title_info(db, title_code)
        name   = info.name if info else title_code
    finally:
        db.close()

    if result:
        await query.edit_message_text(
            t.INV_TITLE_SET.format(name=name), parse_mode="Markdown")
    else:
        await query.edit_message_text(t.INV_TITLE_NOT_FOUND)


# ── /my_cards ────────────────────────────────────────────────

async def my_cards(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(get_locale("en").INV_NOT_REGISTERED_SHORT)
            return
        t = get_locale(user.language_code)
        cards = get_user_cards(db, user.id)
        if not cards:
            await update.message.reply_text(t.INV_CARDS_EMPTY, parse_mode="Markdown")
            return
        card_infos = []
        for uc in cards:
            info = get_card_info(db, uc.card_code)
            card_infos.append((uc, info))
    finally:
        db.close()

    text = t.INV_MY_CARDS_HEADER
    buttons = []
    for uc, info in card_infos:
        name = info.name if info else uc.card_code
        text += f"{'✅' if uc.is_active else '▸'} *{name}*\n"
        if not uc.is_active:
            buttons.append([InlineKeyboardButton(
                t.INV_SELECT_BTN.format(name=name),
                callback_data=f"set_card:{uc.card_code}"
            )])

    await update.message.reply_text(
        text, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons) if buttons else None,
    )


async def set_card_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    card_code = query.data.split(":")[1]

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        result = set_active_card(db, user.id, card_code)
        info   = get_card_info(db, card_code)
        name   = info.name if info else card_code
    finally:
        db.close()

    if result:
        await query.edit_message_text(
            t.INV_CARD_SET.format(name=name), parse_mode="Markdown")
    else:
        await query.edit_message_text(t.INV_CARD_NOT_FOUND)


# ── /set_emoji — кастомный emoji для Premium ─────────────────

async def set_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        if not user_service.is_personal_premium_active(user):
            await update.message.reply_text(
                t.INV_EMOJI_PREMIUM_REQUIRED.format(support_btn=t.MENU_SUPPORT),
                parse_mode="Markdown",
            )
            return
    finally:
        db.close()

    buttons = [
        [InlineKeyboardButton(e, callback_data=f"set_emoji:{e}") for e in ALLOWED_EMOJI[i:i+5]]
        for i in range(0, len(ALLOWED_EMOJI), 5)
    ]
    await update.message.reply_text(
        t.INV_EMOJI_PROMPT,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def set_emoji_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    emoji = query.data.split(":")[1]

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
    finally:
        db.close()

    if emoji not in ALLOWED_EMOJI:
        await query.answer(t.INV_EMOJI_INVALID, show_alert=True)
        return

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user or not user_service.is_personal_premium_active(user):
            return
        user.custom_emoji = emoji
        db.commit()
    finally:
        db.close()

    await query.edit_message_text(
        t.INV_EMOJI_SET.format(emoji=emoji), parse_mode="Markdown")


# ── /set_note — личная заметка для Premium ───────────────────

async def set_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        if not user_service.is_personal_premium_active(user):
            await update.message.reply_text(
                t.INV_NOTE_PREMIUM_REQUIRED, parse_mode="Markdown")
            return
    finally:
        db.close()

    if context.args:
        note = " ".join(context.args).strip()[:60]
        if not note:
            await update.message.reply_text(
                t.INV_NOTE_EMPTY_ERROR, parse_mode="Markdown")
            return
        db = get_session()
        try:
            user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
            user.personal_note = note
            db.commit()
        finally:
            db.close()
        await update.message.reply_text(
            t.INV_NOTE_SAVED.format(note=note), parse_mode="Markdown")
    else:
        await update.message.reply_text(t.INV_NOTE_PROMPT, parse_mode="Markdown")
