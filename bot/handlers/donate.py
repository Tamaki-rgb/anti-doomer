from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import ContextTypes
from db.session import get_session
from bot.services import user_service, guild_service
from bot.locales import get_locale

PERSONAL_PREMIUM_STARS = 99
GUILD_PREMIUM_STARS    = 199
GUILD_PREMIUM_DAYS     = 30


async def donate_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text("👋 Сначала зарегистрируйся — напиши /start")
            return
        t              = get_locale(user.language_code)
        user_premium   = user.is_premium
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
        buttons.append([InlineKeyboardButton(
            "👑 Личный Premium — активен ✅",
            callback_data="donate:already_personal"
        )])
    else:
        buttons.append([InlineKeyboardButton(
            f"👑 Личный Premium — {PERSONAL_PREMIUM_STARS} ⭐ (навсегда)",
            callback_data="donate:personal_premium"
        )])

    # Гильдейский Premium — любой участник гильдии
    if guild:
        if guild_premium and guild_until:
            until_str = guild_until.strftime("%d.%m.%Y")
            buttons.append([InlineKeyboardButton(
                f"🏰 Продлить Premium гильдии (+30 дней) — {GUILD_PREMIUM_STARS} ⭐",
                callback_data="donate:guild_premium"
            )])
            buttons.append([InlineKeyboardButton(
                f"✅ Гильдейский Premium активен до {until_str}",
                callback_data="donate:already_guild"
            )])
        else:
            buttons.append([InlineKeyboardButton(
                f"🏰 Гильдейский Premium — {GUILD_PREMIUM_STARS} ⭐ / 30 дней",
                callback_data="donate:guild_premium"
            )])

    # Кофе — всегда
    buttons.append([InlineKeyboardButton(
        "☕ Купить авторам кофе",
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
        t     = get_locale(user.language_code if user else "ru")
        guild = guild_service.get_guild_by_id(db, user.active_guild_id) \
                if (user and user.active_guild_id) else None
        guild_until = guild.premium_until if guild else None
    finally:
        db.close()

    if action == "already_personal":
        await query.answer("👑 Твой личный Premium уже активен!", show_alert=True)
        return

    if action == "already_guild":
        until = guild_until.strftime("%d.%m.%Y") if guild_until else "?"
        await query.answer(f"🏰 Гильдейский Premium активен до {until}", show_alert=True)
        return

    if action == "personal_premium":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                f"⭐ Оплатить {PERSONAL_PREMIUM_STARS} Stars",
                callback_data="donate:pay_personal"
            )],
            [InlineKeyboardButton("← Назад", callback_data="donate:back")],
        ])
        await query.edit_message_text(
            t.DONATE_PERSONAL_PREMIUM_INFO.format(price=PERSONAL_PREMIUM_STARS),
            parse_mode="Markdown", reply_markup=keyboard,
        )

    elif action == "guild_premium":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                f"⭐ Оплатить {GUILD_PREMIUM_STARS} Stars",
                callback_data="donate:pay_guild"
            )],
            [InlineKeyboardButton("← Назад", callback_data="donate:back")],
        ])
        await query.edit_message_text(
            t.DONATE_GUILD_PREMIUM_INFO.format(
                price=GUILD_PREMIUM_STARS, days=GUILD_PREMIUM_DAYS),
            parse_mode="Markdown", reply_markup=keyboard,
        )

    elif action == "coffee":
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("☕ 15 ⭐", callback_data="donate:pay_coffee:15"),
                InlineKeyboardButton("☕ 30 ⭐", callback_data="donate:pay_coffee:30"),
                InlineKeyboardButton("☕ 50 ⭐", callback_data="donate:pay_coffee:50"),
            ],
            [InlineKeyboardButton("← Назад", callback_data="donate:back")],
        ])
        await query.edit_message_text(
            t.DONATE_COFFEE_INFO, parse_mode="Markdown", reply_markup=keyboard)

    elif action == "pay_personal":
        await context.bot.send_invoice(
            chat_id=query.from_user.id,
            title="👑 Личный Premium — Anti-Doomer",
            description="Покровитель Авантюристов навсегда: emoji, заметка, значок",
            payload="personal_premium",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice("Личный Premium", PERSONAL_PREMIUM_STARS)],
        )

    elif action == "pay_guild":
        await context.bot.send_invoice(
            chat_id=query.from_user.id,
            title="🏰 Гильдейский Premium — Anti-Doomer",
            description=f"Кастомные GIF и плюшки для всей гильдии на {GUILD_PREMIUM_DAYS} дней",
            payload="guild_premium",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice("Гильдейский Premium", GUILD_PREMIUM_STARS)],
        )

    elif action.startswith("pay_coffee"):
        parts = query.data.split(":")
        stars = int(parts[2]) if len(parts) > 2 else 15
        await context.bot.send_invoice(
            chat_id=query.from_user.id,
            title="☕ Кофе для авторов — Anti-Doomer",
            description="Поддержка авторов проекта",
            payload=f"coffee_{stars}",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice("Кофе", stars)],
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
            user.is_premium = True
            db.commit()
            await update.message.reply_text(
                t.DONATE_THANKS.format(hero_name=hero_name), parse_mode="Markdown")
            await update.message.reply_text(
                t.PERSONAL_PREMIUM_ACTIVATED, parse_mode="Markdown")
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
                            caption=f"🎴 *Карточка «{card_info.name}» добавлена в твою коллекцию!*\n\nВыбери её активной: /my_cards",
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
