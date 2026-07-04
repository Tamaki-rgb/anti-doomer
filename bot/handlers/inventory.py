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
            await update.message.reply_text("Напиши /start для регистрации.")
            return
        titles = get_user_titles(db, user.id)
        if not titles:
            await update.message.reply_text(
                "🎖 *Твоя коллекция титулов пуста.*\n\n"
                "Титулы выдаются за участие в ивентах и конкурсах гильдии.",
                parse_mode="Markdown",
            )
            return
        title_infos = []
        for ut in titles:
            info = get_title_info(db, ut.title_code)
            title_infos.append((ut, info))
    finally:
        db.close()

    text = "🎖 *Твои титулы:*\n\n"
    buttons = []
    for ut, info in title_infos:
        name = info.name if info else ut.title_code
        active_mark = " ✅" if ut.is_active else ""
        text += f"{'✅' if ut.is_active else '▸'} *{name}*{active_mark}\n"
        if not ut.is_active:
            buttons.append([InlineKeyboardButton(
                f"Выбрать «{name}»",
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
        result = set_active_title(db, user.id, title_code)
        info   = get_title_info(db, title_code)
        name   = info.name if info else title_code
    finally:
        db.close()

    if result:
        await query.edit_message_text(
            f"✅ Активный титул: *«{name}»*", parse_mode="Markdown")
    else:
        await query.edit_message_text("❌ Титул не найден.")


# ── /my_cards ────────────────────────────────────────────────

async def my_cards(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text("Напиши /start для регистрации.")
            return
        cards = get_user_cards(db, user.id)
        if not cards:
            await update.message.reply_text(
                "🎴 *Твоя коллекция карточек пуста.*\n\n"
                "Карточки выдаются за участие в ивентах гильдии.",
                parse_mode="Markdown",
            )
            return
        card_infos = []
        for uc in cards:
            info = get_card_info(db, uc.card_code)
            card_infos.append((uc, info))
    finally:
        db.close()

    text = "🎴 *Твои карточки:*\n\n"
    buttons = []
    for uc, info in card_infos:
        name = info.name if info else uc.card_code
        text += f"{'✅' if uc.is_active else '▸'} *{name}*\n"
        if not uc.is_active:
            buttons.append([InlineKeyboardButton(
                f"Выбрать «{name}»",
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
        result = set_active_card(db, user.id, card_code)
        info   = get_card_info(db, card_code)
        name   = info.name if info else card_code
    finally:
        db.close()

    if result:
        await query.edit_message_text(
            f"✅ Активная карточка: *«{name}»*", parse_mode="Markdown")
    else:
        await query.edit_message_text("❌ Карточка не найдена.")


# ── /set_emoji — кастомный emoji для Premium ─────────────────

async def set_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        if not user.is_premium:
            await update.message.reply_text(
                "👑 Кастомный emoji доступен только с *Личным Premium*.\n\n"
                "Нажми «💎 Поддержать» чтобы узнать подробнее.",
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
        "⚔️ *Выбери свой кастомный emoji:*\n\n"
        "Он будет отображаться рядом с твоим именем в профиле и лидерборде.",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def set_emoji_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    emoji = query.data.split(":")[1]

    if emoji not in ALLOWED_EMOJI:
        await query.answer("❌ Недопустимый emoji.", show_alert=True)
        return

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user or not user.is_premium:
            return
        user.custom_emoji = emoji
        db.commit()
    finally:
        db.close()

    await query.edit_message_text(
        f"✅ Твой кастомный emoji: *{emoji}*", parse_mode="Markdown")


# ── /set_note — личная заметка для Premium ───────────────────

async def set_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        if not user.is_premium:
            await update.message.reply_text(
                "👑 Личная заметка доступна только с *Личным Premium*.",
                parse_mode="Markdown",
            )
            return
    finally:
        db.close()

    if context.args:
        note = " ".join(context.args)[:60]
        db = get_session()
        try:
            user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
            user.personal_note = note
            db.commit()
        finally:
            db.close()
        await update.message.reply_text(
            f"✅ Личная заметка сохранена:\n_{note}_", parse_mode="Markdown")
    else:
        await update.message.reply_text(
            "📝 Напиши заметку после команды:\n"
            "`/set_note Твой девиз здесь` (до 60 символов)",
            parse_mode="Markdown",
        )
