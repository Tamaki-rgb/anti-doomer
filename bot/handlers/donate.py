from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import ContextTypes
from db.session import get_session
from bot.services import user_service, guild_service
from bot.locales import get_locale

PERSONAL_PREMIUM_STARS = 99
PERSONAL_PREMIUM_DAYS  = 90  # 3 месяца
GUILD_PREMIUM_STARS    = 199
GUILD_PREMIUM_DAYS     = 30


async def donate_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return
        t              = get_locale(user.language_code)
        user_premium   = user_service.is_personal_premium_active(user)
        user_premium_until = user.premium_until
        user_done      = user.quests_done
        guild          = guild_service.get_guild_by_id(db, user.active_guild_id) \
                         if user.active_guild_id else None
        guild_premium  = guild.is_premium if guild else False
        guild_until    = guild.premium_until if guild else None
    finally:
        db.close()

    buttons = []

    # Личный Premium — показываем всем
    if user_premium:
        if user_premium_until:
            personal_label = t.DONATE_PERSONAL_ACTIVE_UNTIL.format(
                until=user_premium_until.strftime('%d.%m.%Y'))
        else:
            personal_label = t.DONATE_PERSONAL_ACTIVE
        buttons.append([InlineKeyboardButton(
            personal_label,
            callback_data="donate:already_personal"
        )])
    else:
        buttons.append([InlineKeyboardButton(
            t.DONATE_PERSONAL_BTN.format(price=PERSONAL_PREMIUM_STARS, days=PERSONAL_PREMIUM_DAYS),
            callback_data="donate:personal_premium"
        )])

    # Гильдейский Premium — любой участник гильдии
    if guild:
        if guild_premium and guild_until:
            until_str = guild_until.strftime("%d.%m.%Y")
            buttons.append([InlineKeyboardButton(
                t.DONATE_GUILD_EXTEND_BTN.format(days=GUILD_PREMIUM_DAYS, price=GUILD_PREMIUM_STARS),
                callback_data="donate:guild_premium"
            )])
            buttons.append([InlineKeyboardButton(
                t.DONATE_GUILD_ACTIVE_UNTIL_BTN.format(until=until_str),
                callback_data="donate:already_guild"
            )])
        else:
            buttons.append([InlineKeyboardButton(
                t.DONATE_GUILD_BTN.format(price=GUILD_PREMIUM_STARS, days=30),
                callback_data="donate:guild_premium"
            )])

    # Кофе — всегда
    buttons.append([InlineKeyboardButton(
        t.DONATE_COFFEE_BTN,
        callback_data="donate:coffee"
    )])

    await update.message.reply_text(
        t.DONATE_MENU, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def donate_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    action = query.data.split(":")[1]

    db = get_session()
    try:
        user  = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t     = get_locale(user.language_code if user else "en")
        guild = guild_service.get_guild_by_id(db, user.active_guild_id) \
                if (user and user.active_guild_id) else None
        guild_until   = guild.premium_until if guild else None
        personal_until = user.premium_until if user else None
    finally:
        db.close()

    if action == "already_personal":
        if personal_until:
            await query.answer(
                t.DONATE_PERSONAL_ACTIVE_ALERT.format(until=personal_until.strftime('%d.%m.%Y')),
                show_alert=True)
        else:
            await query.answer(t.DONATE_PERSONAL_ACTIVE_ALERT_NO_DATE, show_alert=True)
        return

    if action == "already_guild":
        until = guild_until.strftime("%d.%m.%Y") if guild_until else "?"
        await query.answer(t.DONATE_GUILD_ACTIVE_ALERT.format(until=until), show_alert=True)
        return

    if action == "personal_premium":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                t.DONATE_PAY_STARS_BTN.format(price=PERSONAL_PREMIUM_STARS),
                callback_data="donate:pay_personal"
            )],
            [InlineKeyboardButton(t.DONATE_BACK_BTN, callback_data="donate:back")],
        ])
        await query.edit_message_text(
            t.DONATE_PERSONAL_PREMIUM_INFO.format(
                price=PERSONAL_PREMIUM_STARS, days=PERSONAL_PREMIUM_DAYS),
            parse_mode="Markdown", reply_markup=keyboard,
        )

    elif action == "guild_premium":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                t.DONATE_PAY_STARS_BTN.format(price=GUILD_PREMIUM_STARS),
                callback_data="donate:pay_guild"
            )],
            [InlineKeyboardButton(t.DONATE_BACK_BTN, callback_data="donate:back")],
        ])
        await query.edit_message_text(
            t.DONATE_GUILD_PREMIUM_INFO.format(
                price=GUILD_PREMIUM_STARS, days=GUILD_PREMIUM_DAYS),
            parse_mode="Markdown", reply_markup=keyboard,
        )

    elif action == "coffee":
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(t.DONATE_COFFEE_15, callback_data="donate:pay_coffee:15"),
                InlineKeyboardButton(t.DONATE_COFFEE_30, callback_data="donate:pay_coffee:30"),
                InlineKeyboardButton(t.DONATE_COFFEE_50, callback_data="donate:pay_coffee:50"),
            ],
            [InlineKeyboardButton(t.DONATE_BACK_BTN, callback_data="donate:back")],
        ])
        await query.edit_message_text(
            t.DONATE_COFFEE_INFO, parse_mode="Markdown", reply_markup=keyboard)

    elif action == "pay_personal":
        await context.bot.send_invoice(
            chat_id=query.from_user.id,
            title=t.DONATE_INVOICE_PERSONAL_TITLE,
            description=t.DONATE_INVOICE_PERSONAL_DESC.format(days=PERSONAL_PREMIUM_DAYS),
            payload="personal_premium",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice(t.DONATE_INVOICE_PERSONAL_LABEL, PERSONAL_PREMIUM_STARS)],
        )

    elif action == "pay_guild":
        await context.bot.send_invoice(
            chat_id=query.from_user.id,
            title=t.DONATE_INVOICE_GUILD_TITLE,
            description=t.DONATE_INVOICE_GUILD_DESC.format(days=GUILD_PREMIUM_DAYS),
            payload="guild_premium",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice(t.DONATE_INVOICE_GUILD_LABEL, GUILD_PREMIUM_STARS)],
        )

    elif action.startswith("pay_coffee"):
        parts = query.data.split(":")
        stars = int(parts[2]) if len(parts) > 2 else 15
        await context.bot.send_invoice(
            chat_id=query.from_user.id,
            title=t.DONATE_INVOICE_COFFEE_TITLE,
            description=t.DONATE_INVOICE_COFFEE_DESC,
            payload=f"coffee_{stars}",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice(t.DONATE_INVOICE_COFFEE_LABEL, stars)],
        )

    elif action == "back":
        await query.delete_message()


async def precheckout_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.pre_checkout_query.answer(ok=True)


async def successful_payment_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    payload = update.message.successful_payment.invoice_payload
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        hero_name = user.hero_name

        if payload == "personal_premium":
            user = user_service.grant_personal_premium(db, user, PERSONAL_PREMIUM_DAYS)
            until_str = user.premium_until.strftime("%d.%m.%Y")
            await update.message.reply_text(
                t.DONATE_THANKS.format(hero_name=hero_name), parse_mode="Markdown")
            await update.message.reply_text(
                t.PERSONAL_PREMIUM_ACTIVATED.format(until=until_str), parse_mode="Markdown")
            # Автовыдача карточки "premium" если она есть в каталоге
            try:
                from bot.services.title_service import grant_card, get_card_info
                card_info = get_card_info(db, "premium")
                if card_info:
                    result = grant_card(db, user.id, "premium")
                    if result:
                        await context.bot.send_photo(
                            chat_id=update.effective_user.id,
                            photo=card_info.image_file_id,
                            caption=t.DONATE_CARD_ADDED_CAPTION.format(card_name=card_info.name),
                            parse_mode="Markdown",
                        )
            except Exception:
                pass

        elif payload == "guild_premium":
            guild = guild_service.get_guild_by_id(db, user.active_guild_id)
            if guild:
                guild = guild_service.extend_premium(db, guild, GUILD_PREMIUM_DAYS)
                guild_title = guild.title
                until_str   = guild.premium_until.strftime("%d.%m.%Y")
                guild_chat  = guild.telegram_chat_id

                await update.message.reply_text(
                    t.DONATE_THANKS.format(hero_name=hero_name), parse_mode="Markdown")
                await update.message.reply_text(
                    t.GUILD_PREMIUM_ACTIVATED.format(
                        guild_title=guild_title,
                        days=GUILD_PREMIUM_DAYS,
                        until=until_str,
                    ),
                    parse_mode="Markdown",
                )
                await context.bot.send_message(
                    chat_id=guild_chat,
                    text=t.GUILD_PREMIUM_ANNOUNCED.format(
                        hero_name=hero_name,
                        guild_title=guild_title,
                        until=until_str,
                    ),
                    parse_mode="Markdown",
                )

        elif payload.startswith("coffee_"):
            await update.message.reply_text(
                t.DONATE_THANKS.format(hero_name=hero_name), parse_mode="Markdown")
    finally:
        db.close()
