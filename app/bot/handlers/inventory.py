"""
Инвентарь пользователя — титулы, карточки, Premium-косметика.

Заменены отдельные `get_user_titles/get_user_cards/set_active_title/
set_active_card` из оригинального `title_service.py` на обобщённый
`item_service` с параметром `ItemType.TITLE`/`ItemType.CARD`.
"""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from app.bot.handlers.registration import _MARKDOWN_BREAKING_CHARS
from app.bot.locales import get_locale
from app.db.session import session_scope
from app.domain.enums import ItemType
from app.services import item_service, user_service

ALLOWED_EMOJI = [
    "⚔️", "🗡️", "🛡️", "🏹", "🔥", "💫", "⭐", "🌙",
    "💎", "👁️", "🐉", "🦅", "🌊", "❄️", "🌿", "🌸",
    "🎭", "🎯", "🏆", "✨",
]


# ── /my_titles ───────────────────────────────────────────────

async def my_titles(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(get_locale("en").INV_NOT_REGISTERED_SHORT)
            return
        t = get_locale(user.language_code)
        titles = item_service.get_user_items(db, user.id, ItemType.TITLE)
        if not titles:
            await update.message.reply_text(t.INV_TITLES_EMPTY, parse_mode="Markdown")
            return

        text = t.INV_MY_TITLES_HEADER
        buttons = []
        for owned in titles:
            info = item_service.get_item_info(db, ItemType.TITLE, owned.item_code)
            name = info.name if info else owned.item_code
            active_mark = " ✅" if owned.is_active else ""
            text += f"{'✅' if owned.is_active else '▸'} *{name}*{active_mark}\n"
            if not owned.is_active:
                buttons.append([InlineKeyboardButton(t.INV_SELECT_BTN.format(name=name), callback_data=f"set_title:{owned.item_code}")])

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons) if buttons else None)


async def set_title_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    title_code = query.data.split(":")[1]

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        result = item_service.set_active_item(db, user.id, ItemType.TITLE, title_code)
        info = item_service.get_item_info(db, ItemType.TITLE, title_code)
        name = info.name if info else title_code

    if result:
        await query.edit_message_text(t.INV_TITLE_SET.format(name=name), parse_mode="Markdown")
    else:
        await query.edit_message_text(t.INV_TITLE_NOT_FOUND)


# ── /my_cards ────────────────────────────────────────────────

async def my_cards(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(get_locale("en").INV_NOT_REGISTERED_SHORT)
            return
        t = get_locale(user.language_code)
        cards = item_service.get_user_items(db, user.id, ItemType.CARD)
        if not cards:
            await update.message.reply_text(t.INV_CARDS_EMPTY, parse_mode="Markdown")
            return

        text = t.INV_MY_CARDS_HEADER
        buttons = []
        for owned in cards:
            info = item_service.get_item_info(db, ItemType.CARD, owned.item_code)
            name = info.name if info else owned.item_code
            text += f"{'✅' if owned.is_active else '▸'} *{name}*\n"
            if not owned.is_active:
                buttons.append([InlineKeyboardButton(t.INV_SELECT_BTN.format(name=name), callback_data=f"set_card:{owned.item_code}")])

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons) if buttons else None)


async def set_card_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    card_code = query.data.split(":")[1]

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        result = item_service.set_active_item(db, user.id, ItemType.CARD, card_code)
        info = item_service.get_item_info(db, ItemType.CARD, card_code)
        name = info.name if info else card_code

    if result:
        await query.edit_message_text(t.INV_CARD_SET.format(name=name), parse_mode="Markdown")
    else:
        await query.edit_message_text(t.INV_CARD_NOT_FOUND)


# ── /set_emoji — кастомный emoji для Premium ─────────────────

async def set_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        if not user_service.is_personal_premium_active(user):
            await update.message.reply_text(t.INV_EMOJI_PREMIUM_REQUIRED.format(support_btn=t.MENU_SUPPORT), parse_mode="Markdown")
            return

    buttons = [
        [InlineKeyboardButton(e, callback_data=f"set_emoji:{e}") for e in ALLOWED_EMOJI[i:i + 5]]
        for i in range(0, len(ALLOWED_EMOJI), 5)
    ]
    await update.message.reply_text(t.INV_EMOJI_PROMPT, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons))


async def set_emoji_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    emoji = query.data.split(":")[1]

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")

        if emoji not in ALLOWED_EMOJI:
            await query.answer(t.INV_EMOJI_INVALID, show_alert=True)
            return
        if not user or not user_service.is_personal_premium_active(user):
            return
        user_service.set_custom_emoji(db, user, emoji)

    await query.edit_message_text(t.INV_EMOJI_SET.format(emoji=emoji), parse_mode="Markdown")


# ── /set_note — личная заметка для Premium ───────────────────

async def set_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        if not user_service.is_personal_premium_active(user):
            await update.message.reply_text(t.INV_NOTE_PREMIUM_REQUIRED, parse_mode="Markdown")
            return

        if not context.args:
            await update.message.reply_text(t.INV_NOTE_PROMPT, parse_mode="Markdown")
            return

        note = " ".join(context.args).strip().translate(_MARKDOWN_BREAKING_CHARS)
        was_truncated = len(note) > 60
        note = note[:60]
        if not note:
            await update.message.reply_text(t.INV_NOTE_EMPTY_ERROR, parse_mode="Markdown")
            return
        user_service.set_personal_note(db, user, note)

    await update.message.reply_text(t.INV_NOTE_SAVED.format(note=note), parse_mode="Markdown")
    if was_truncated:
        await update.message.reply_text(t.INV_NOTE_TRUNCATED)
