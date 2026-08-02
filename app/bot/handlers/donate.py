"""
Донат-меню и обработка Telegram Stars инвойсов.

Цены/сроки (`PERSONAL_PREMIUM_STARS`, `GUILD_PREMIUM_DAYS`, ...) взяты из
`app/domain/balance.py`, а не объявлены заново в хендлере, как в оригинале —
теперь это то же самое число, что видит вся остальная система.
"""
from __future__ import annotations

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice, Update
from telegram.ext import ContextTypes

from app.bot.locales import get_locale
from app.db.session import session_scope
from app.domain import balance
from app.domain.enums import GuildRole
from app.services import guild_service, rewards_service, user_service

logger = logging.getLogger(__name__)

PERSONAL_PREMIUM_STARS = balance.PERSONAL_PREMIUM_STARS
PERSONAL_PREMIUM_DAYS = balance.PERSONAL_PREMIUM_DEFAULT_DAYS
GUILD_PREMIUM_STARS = balance.GUILD_PREMIUM_STARS
GUILD_PREMIUM_DAYS = balance.GUILD_PREMIUM_DAYS


async def donate_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        user_premium = user_service.is_personal_premium_active(user)
        user_premium_until = user.premium_until
        guild = guild_service.get_guild_by_id(db, user.active_guild_id) if user.active_guild_id else None
        guild_premium = guild.is_premium if guild else False
        guild_until = guild.premium_until if guild else None

    buttons = []

    if user_premium:
        label = (
            t.DONATE_PERSONAL_ACTIVE_UNTIL.format(until=user_premium_until.strftime("%d.%m.%Y"))
            if user_premium_until else t.DONATE_PERSONAL_ACTIVE
        )
        # НАЙДЕННЫЙ БАГ: раньше активный личный Premium предлагал ТОЛЬКО
        # неактивную "уже активен" кнопку — продлить было нельзя вообще
        # (в отличие от гильдийного Premium, у которого кнопка продления
        # уже была). Теперь симметрично: продление доступно всегда.
        buttons.append([InlineKeyboardButton(
            t.DONATE_PERSONAL_EXTEND_BTN.format(days=PERSONAL_PREMIUM_DAYS, price=PERSONAL_PREMIUM_STARS),
            callback_data="donate:personal_premium",
        )])
        buttons.append([InlineKeyboardButton(label, callback_data="donate:already_personal")])
    else:
        buttons.append([InlineKeyboardButton(
            t.DONATE_PERSONAL_BTN.format(price=PERSONAL_PREMIUM_STARS, days=PERSONAL_PREMIUM_DAYS),
            callback_data="donate:personal_premium",
        )])

    if guild:
        if guild_premium and guild_until:
            until_str = guild_until.strftime("%d.%m.%Y")
            buttons.append([InlineKeyboardButton(
                t.DONATE_GUILD_EXTEND_BTN.format(days=GUILD_PREMIUM_DAYS, price=GUILD_PREMIUM_STARS),
                callback_data="donate:guild_premium",
            )])
            buttons.append([InlineKeyboardButton(t.DONATE_GUILD_ACTIVE_UNTIL_BTN.format(until=until_str), callback_data="donate:already_guild")])
        else:
            buttons.append([InlineKeyboardButton(
                t.DONATE_GUILD_BTN.format(price=GUILD_PREMIUM_STARS, days=GUILD_PREMIUM_DAYS),
                callback_data="donate:guild_premium",
            )])

    buttons.append([InlineKeyboardButton(t.DONATE_COFFEE_BTN, callback_data="donate:coffee")])

    menu_text = t.DONATE_MENU.format(
        personal_price=PERSONAL_PREMIUM_STARS, personal_days=PERSONAL_PREMIUM_DAYS,
        guild_price=GUILD_PREMIUM_STARS, guild_days=GUILD_PREMIUM_DAYS,
    )
    await update.message.reply_text(menu_text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons))


async def donate_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    БАГ-ФИКС: раньше здесь был безусловный `await query.answer()` в самом
    начале, а затем для веток "already_personal"/"already_guild" — ЕЩЁ ОДИН
    `query.answer(..., show_alert=True)`. Telegram Bot API разрешает вызвать
    answerCallbackQuery РОВНО ОДИН РАЗ на конкретный callback_query — второй
    вызов гарантированно возвращает ошибку (query id уже "использован").
    Это разваливало ветку без видимого сообщения пользователю (PTB просто
    логирует необработанное исключение) — то самое "кнопки лагают".
    Теперь answer() вызывается ровно один раз, с нужным текстом сразу.
    """
    query = update.callback_query
    action = query.data.split(":")[1]

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
        guild = guild_service.get_guild_by_id(db, user.active_guild_id) if (user and user.active_guild_id) else None
        guild_until = guild.premium_until if guild else None
        personal_until = user.premium_until if user else None
        is_guild_owner = False
        if guild and user:
            role = guild_service.get_user_role(db, user.id, guild.id)
            is_guild_owner = role == GuildRole.OWNER.value

    if action == "already_personal":
        if personal_until:
            await query.answer(t.DONATE_PERSONAL_ACTIVE_ALERT.format(until=personal_until.strftime("%d.%m.%Y")), show_alert=True)
        else:
            await query.answer(t.DONATE_PERSONAL_ACTIVE_ALERT_NO_DATE, show_alert=True)
        return

    if action == "already_guild":
        until = guild_until.strftime("%d.%m.%Y") if guild_until else "?"
        await query.answer(t.DONATE_GUILD_ACTIVE_ALERT.format(until=until), show_alert=True)
        return

    # БАГ-ФИКС: DONATE_GUILD_PREMIUM_INFO явно пишет "только для владельца
    # гильдии", но раньше это нигде не проверялось — любой участник мог
    # дойти до оплаты. Теперь текст и код согласованы: не-владельца сразу
    # предупреждаем алертом и не даём пройти дальше по этой ветке.
    if action in ("guild_premium", "pay_guild") and guild and not is_guild_owner:
        await query.answer(t.DONATE_GUILD_OWNER_ONLY, show_alert=True)
        return

    await query.answer()

    try:
        if action == "personal_premium":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton(t.DONATE_PAY_STARS_BTN.format(price=PERSONAL_PREMIUM_STARS), callback_data="donate:pay_personal")],
                [InlineKeyboardButton(t.DONATE_BACK_BTN, callback_data="donate:back")],
            ])
            await query.edit_message_text(
                t.DONATE_PERSONAL_PREMIUM_INFO.format(price=PERSONAL_PREMIUM_STARS, days=PERSONAL_PREMIUM_DAYS),
                parse_mode="Markdown", reply_markup=keyboard,
            )

        elif action == "guild_premium":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton(t.DONATE_PAY_STARS_BTN.format(price=GUILD_PREMIUM_STARS), callback_data="donate:pay_guild")],
                [InlineKeyboardButton(t.DONATE_BACK_BTN, callback_data="donate:back")],
            ])
            await query.edit_message_text(
                t.DONATE_GUILD_PREMIUM_INFO.format(price=GUILD_PREMIUM_STARS, days=GUILD_PREMIUM_DAYS),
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
            await query.edit_message_text(t.DONATE_COFFEE_INFO, parse_mode="Markdown", reply_markup=keyboard)

        elif action == "pay_personal":
            await context.bot.send_invoice(
                chat_id=query.from_user.id, title=t.DONATE_INVOICE_PERSONAL_TITLE,
                description=t.DONATE_INVOICE_PERSONAL_DESC.format(days=PERSONAL_PREMIUM_DAYS),
                payload="personal_premium", provider_token="", currency="XTR",
                prices=[LabeledPrice(t.DONATE_INVOICE_PERSONAL_LABEL, PERSONAL_PREMIUM_STARS)],
            )

        elif action == "pay_guild":
            await context.bot.send_invoice(
                chat_id=query.from_user.id, title=t.DONATE_INVOICE_GUILD_TITLE,
                description=t.DONATE_INVOICE_GUILD_DESC.format(days=GUILD_PREMIUM_DAYS),
                payload="guild_premium", provider_token="", currency="XTR",
                prices=[LabeledPrice(t.DONATE_INVOICE_GUILD_LABEL, GUILD_PREMIUM_STARS)],
            )

        elif action.startswith("pay_coffee"):
            parts = query.data.split(":")
            stars = int(parts[2]) if len(parts) > 2 else balance.COFFEE_DONATION_OPTIONS_STARS[0]
            await context.bot.send_invoice(
                chat_id=query.from_user.id, title=t.DONATE_INVOICE_COFFEE_TITLE,
                description=t.DONATE_INVOICE_COFFEE_DESC, payload=f"coffee_{stars}",
                provider_token="", currency="XTR",
                prices=[LabeledPrice(t.DONATE_INVOICE_COFFEE_LABEL, stars)],
            )

        elif action == "back":
            await query.delete_message()

    except Exception:
        # БАГ-ФИКС: раньше исключение здесь (например, BadRequest от
        # send_invoice, если провайдер Stars временно недоступен, или от
        # edit_message_text) просто утекало в дефолтный обработчик ошибок
        # PTB — пользователь видел кнопку, которая "ничего не делает".
        # Теперь ошибка логируется с деталями и пользователь получает
        # понятное сообщение вместо тишины.
        logger.exception("donate_callback: сбой на действии '%s' (user=%s)", action, query.from_user.id)
        try:
            await query.message.reply_text(t.ERROR_GENERIC)
        except Exception:
            pass


async def precheckout_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.pre_checkout_query.answer(ok=True)


async def successful_payment_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    payload = update.message.successful_payment.invoice_payload

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        hero_name = user.hero_name

        if payload == "personal_premium":
            user_service.grant_personal_premium(db, user, PERSONAL_PREMIUM_DAYS)
            until_str = user.premium_until.strftime("%d.%m.%Y")
            await update.message.reply_text(t.DONATE_THANKS.format(hero_name=hero_name), parse_mode="Markdown")
            await update.message.reply_text(t.PERSONAL_PREMIUM_ACTIVATED.format(until=until_str), parse_mode="Markdown")

            granted = rewards_service.grant_premium_card(db, user.id)
            if granted:
                await context.bot.send_photo(
                    chat_id=update.effective_user.id, photo=granted["file_id"],
                    caption=t.DONATE_CARD_ADDED_CAPTION.format(card_name=granted["name"]), parse_mode="Markdown",
                )

        elif payload == "guild_premium":
            guild = guild_service.get_guild_by_id(db, user.active_guild_id) if user.active_guild_id else None
            if guild:
                guild_service.extend_premium(db, guild, GUILD_PREMIUM_DAYS)
                guild_title, until_str, guild_chat = guild.title, guild.premium_until.strftime("%d.%m.%Y"), guild.telegram_chat_id

                await update.message.reply_text(t.DONATE_THANKS.format(hero_name=hero_name), parse_mode="Markdown")
                await update.message.reply_text(
                    t.GUILD_PREMIUM_ACTIVATED.format(guild_title=guild_title, days=GUILD_PREMIUM_DAYS, until=until_str),
                    parse_mode="Markdown",
                )
                await context.bot.send_message(
                    chat_id=guild_chat,
                    text=t.GUILD_PREMIUM_ANNOUNCED.format(hero_name=hero_name, guild_title=guild_title, until=until_str),
                    parse_mode="Markdown",
                )

        elif payload.startswith("coffee_"):
            await update.message.reply_text(t.DONATE_THANKS.format(hero_name=hero_name), parse_mode="Markdown")
