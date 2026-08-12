"""
Ежедневные обязательства — CRUD (список/добавление/удаление/статистика)
и обработка ответов на ежедневный чек-ин (см. app/bot/scheduler для самой
рассылки вопросов в 19:00).

Философия: бот не мотивирует и не хвалит "успех". Он лишь честно фиксирует
факт и отражает его гильдии — см. цитаты в локалях (COMMITMENT_YES_QUOTES/
COMMITMENT_NO_QUOTES).
"""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes,
    ConversationHandler, MessageHandler, filters,
)

from app.bot.keyboards.commitments import build_checkin_keyboard
from app.bot.locales import get_locale
from app.bot.media import send_guild_gif
from app.db.session import session_scope
from app.domain import balance
from app.domain.enums import CommitmentLogStatus, GuildEventType
from app.services import commitment_service, guild_service, user_service

ADD_TITLE, ADD_DESC = range(80, 82)
DELETE_CONFIRM = 83


def _list_keyboard(t, commitments, can_add: bool) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(f"📿 {c.title} (🔥{c.current_streak})", callback_data=f"commit_open:{c.id}")] for c in commitments]
    if can_add:
        rows.append([InlineKeyboardButton(t.COMMIT_ADD_BTN, callback_data="commit_add")])
    return InlineKeyboardMarkup(rows) if rows else None


async def commitments_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.effective_message.reply_text(get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        commitments = commitment_service.get_user_commitments(db, user.id)
        can_add = commitment_service.count_active(db, user.id) < balance.COMMITMENT_LIMIT_PER_USER

        if not commitments:
            text = t.COMMIT_EMPTY
        else:
            text = t.COMMIT_MENU_HEADER
            for c in commitments:
                text += t.COMMIT_LIST_ITEM.format(title=c.title, streak=c.current_streak)

        keyboard = _list_keyboard(t, commitments, can_add)

    target = update.callback_query.message if update.callback_query else update.message
    if update.callback_query:
        await update.callback_query.answer()
        try:
            await target.edit_text(text, parse_mode="Markdown", reply_markup=keyboard)
            return
        except Exception:
            pass
    await target.reply_text(text, parse_mode="Markdown", reply_markup=keyboard)


async def commitment_open_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    commitment_id = int(query.data.split(":")[1])

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
        commitment = commitment_service.get_commitment(db, commitment_id)
        if not commitment or commitment.user_id != user.id:
            await query.edit_message_text(t.ERROR_GENERIC)
            return
        stats = commitment_service.get_stats(db, commitment)
        title, description = commitment.title, commitment.description

    desc_line = f"\n_{description}_" if description else ""
    text = (
        t.COMMIT_DETAILS_HEADER.format(title=title, description_line=desc_line, streak=stats["current_streak"])
        + "\n"
        + t.COMMIT_STATS_TEXT.format(
            title=title, current_streak=stats["current_streak"], best_streak=stats["best_streak"],
            times_completed=stats["times_completed"], percentage=stats["percentage"],
            days_since_created=stats["days_since_created"],
        )
    )
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.COMMIT_DELETE_BTN, callback_data=f"commit_del:{commitment_id}")],
        [InlineKeyboardButton(t.COMMIT_BACK_BTN, callback_data="commit_back")],
    ])
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)


async def commitment_back_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await commitments_menu(update, context)


async def commitment_delete_confirm_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    commitment_id = int(query.data.split(":")[1])

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
        commitment = commitment_service.get_commitment(db, commitment_id)
        if not commitment or commitment.user_id != user.id:
            await query.edit_message_text(t.ERROR_GENERIC)
            return
        title = commitment.title

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(t.COMMIT_DELETE_YES_BTN, callback_data=f"commit_del_yes:{commitment_id}"),
        InlineKeyboardButton(t.COMMIT_DELETE_NO_BTN, callback_data=f"commit_open:{commitment_id}"),
    ]])
    await query.edit_message_text(t.COMMIT_DELETE_CONFIRM.format(title=title), parse_mode="Markdown", reply_markup=keyboard)


async def commitment_delete_execute_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    commitment_id = int(query.data.split(":")[1])

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
        commitment = commitment_service.get_commitment(db, commitment_id)
        if not commitment or commitment.user_id != user.id:
            await query.edit_message_text(t.ERROR_GENERIC)
            return
        title = commitment.title
        commitment_service.delete_commitment(db, commitment)

    await query.edit_message_text(t.COMMIT_DELETED.format(title=title), parse_mode="Markdown")


# ── Добавление ───────────────────────────────────────────────

async def commit_add_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id if query else update.effective_user.id)
        if not user:
            return ConversationHandler.END
        t = get_locale(user.language_code)
        if commitment_service.count_active(db, user.id) >= balance.COMMITMENT_LIMIT_PER_USER:
            text = t.COMMIT_LIMIT_REACHED.format(limit=balance.COMMITMENT_LIMIT_PER_USER)
            if query:
                await query.answer()
                await query.edit_message_text(text, parse_mode="Markdown")
            else:
                await update.message.reply_text(text, parse_mode="Markdown")
            return ConversationHandler.END
        context.user_data["commit_lang"] = user.language_code

    if query:
        await query.answer()
        await query.message.reply_text(t.COMMIT_ADD_ASK_TITLE, parse_mode="Markdown")
    else:
        await update.message.reply_text(t.COMMIT_ADD_ASK_TITLE, parse_mode="Markdown")
    return ADD_TITLE


async def commit_add_got_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    t = get_locale(context.user_data.get("commit_lang", "ru"))
    title = update.message.text.strip()
    if len(title) > 100:
        await update.message.reply_text(t.COMMIT_ADD_TITLE_TOO_LONG)
        return ADD_TITLE
    context.user_data["commit_title"] = title
    await update.message.reply_text(t.COMMIT_ADD_ASK_DESC, parse_mode="Markdown")
    return ADD_DESC


async def commit_add_got_desc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    t = get_locale(context.user_data.get("commit_lang", "ru"))
    text = update.message.text.strip()
    description = None if text == "/skip" else text
    if description and len(description) > 300:
        await update.message.reply_text(t.COMMIT_ADD_DESC_TOO_LONG)
        return ADD_DESC

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        commitment = commitment_service.create_commitment(db, user.id, context.user_data["commit_title"], description)
        if commitment is None:
            await update.message.reply_text(t.COMMIT_LIMIT_REACHED.format(limit=balance.COMMITMENT_LIMIT_PER_USER), parse_mode="Markdown")
            return ConversationHandler.END
        title = commitment.title

    await update.message.reply_text(t.COMMIT_CREATED.format(title=title), parse_mode="Markdown")
    return ConversationHandler.END


# ── Чек-ин ───────────────────────────────────────────────────

async def commitment_answer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    from datetime import date as date_cls

    from app.bot.locales import common as locale_common

    query = update.callback_query
    parts = query.data.split(":")
    commitment_id = int(parts[1])
    button_date = date_cls.fromisoformat(parts[2])
    answer = parts[3]

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
        commitment = commitment_service.get_commitment(db, commitment_id)
        if not commitment or commitment.user_id != user.id:
            await query.answer(t.ERROR_GENERIC, show_alert=True)
            return

        # Кнопка отвечает СТРОГО за ту дату, что в ней зашита — не за
        # "сегодня вообще" (см. докстринг build_checkin_keyboard). Устаревшая
        # (многодневной давности) кнопка теперь честно отклоняется, а не
        # тихо отвечает за текущий pending-чек-ин.
        if button_date != date_cls.today():
            await query.answer(t.COMMIT_CHECKIN_STALE_BTN, show_alert=True)
            return

        log = commitment_service.get_today_log(db, commitment_id, today=button_date)
        if not log or log.status != CommitmentLogStatus.PENDING.value:
            # Уже отвечено (или лог не найден) — не даём отвечать повторно.
            await query.answer()
            return

        if answer == "snooze":
            if log.snoozed:
                await query.answer()
                return
            commitment_service.mark_snoozed(db, log)
            title, telegram_user_id, lang = commitment.title, user.telegram_user_id, user.language_code
            await query.answer(t.COMMIT_SNOOZED_MSG)
            await query.edit_message_text(t.COMMIT_SNOOZED_MSG, parse_mode="Markdown")
            _schedule_snooze_reminder(context, commitment_id, telegram_user_id)
            return

        await query.answer()

        if answer == "yes":
            commitment_service.answer_yes(db, commitment, log)
            user_service.add_commitment_xp(db, user, balance.COMMITMENT_XP_REWARD)
        else:
            commitment_service.answer_no(db, commitment, log)

        title, streak, guild_id = commitment.title, commitment.current_streak, user.active_guild_id
        hero_name, lang, telegram_user_id = user.hero_name, user.language_code, user.telegram_user_id

        if guild_id:
            event_type = GuildEventType.COMMITMENT_DONE.value if answer == "yes" else GuildEventType.COMMITMENT_MISSED.value
            guild_service.log_event(db, guild_id, event_type, user_id=user.id, payload=title)

    t = get_locale(lang)

    if answer == "yes":
        quote = locale_common.random_commitment_quote(t.COMMITMENT_YES_QUOTES)
        await query.edit_message_text(
            t.COMMIT_CHECKIN_YES_RESPONSE.format(title=title, streak=streak, xp=balance.COMMITMENT_XP_REWARD, quote=quote),
            parse_mode="Markdown",
        )
        # Гифка только на "Да" — на "Нет" по философии АнтиДумера бот не давит визуально.
        with session_scope() as db3:
            await send_guild_gif(context.bot, telegram_user_id, "success", db3, guild_id)
    else:
        quote = locale_common.random_commitment_quote(t.COMMITMENT_NO_QUOTES)
        await query.edit_message_text(t.COMMIT_CHECKIN_NO_RESPONSE.format(quote=quote), parse_mode="Markdown")

    if guild_id:
        with session_scope() as db4:
            guild = guild_service.get_guild_by_id(db4, guild_id)
        if guild:
            group_text = (
                t.GROUP_COMMITMENT_DONE.format(hero_name=hero_name, title=title) if answer == "yes"
                else t.GROUP_COMMITMENT_MISSED.format(hero_name=hero_name, title=title)
            )
            try:
                await context.bot.send_message(chat_id=guild.telegram_chat_id, text=group_text, parse_mode="Markdown")
            except Exception:
                pass


def _schedule_snooze_reminder(context: ContextTypes.DEFAULT_TYPE, commitment_id: int, telegram_user_id: int) -> None:
    """
    Планирует одноразовое напоминание через balance.COMMITMENT_SNOOZE_HOURS
    через apscheduler-инстанс, сохранённый в bot_data (см. app/bot/main.py
    post_init -> start_scheduler). Второй раз кнопка "напомнить" не
    предлагается — только Да/Нет (см. build_checkin_keyboard(with_snooze=False)).
    """
    scheduler = context.application.bot_data.get("scheduler")
    if not scheduler:
        return
    from datetime import date, datetime, timedelta

    async def _send_reminder(app):
        with session_scope() as db:
            log = commitment_service.get_today_log(db, commitment_id)
            commitment = commitment_service.get_commitment(db, commitment_id)
            if not log or log.status != CommitmentLogStatus.PENDING.value or not commitment or not commitment.is_active:
                return
            title, user = commitment.title, user_service.get_user_by_id(db, commitment.user_id)
            lang = user.language_code if user else "en"
            # Отмечаем ДО отправки (тот же паттерн, что и в других джобах
            # этого проекта, например quest_service.mark_notified) — иначе
            # рестарт бота ровно между этой строкой и успешной отправкой
            # сообщения снова считал бы напоминание неотправленным.
            commitment_service.mark_snooze_reminder_sent(db, log)

        t = get_locale(lang)
        keyboard = build_checkin_keyboard(commitment_id, date.today(), t, with_snooze=False)
        try:
            await app.bot.send_message(
                chat_id=telegram_user_id, text=t.COMMIT_SNOOZE_REMINDER_QUESTION.format(title=title),
                parse_mode="Markdown", reply_markup=keyboard,
            )
        except Exception:
            pass

    run_at = datetime.now() + timedelta(hours=balance.COMMITMENT_SNOOZE_HOURS)
    scheduler.add_job(_send_reminder, "date", run_date=run_at, args=[context.application], id=f"commit_snooze_{commitment_id}_{run_at.timestamp()}")


async def _cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    НАЙДЕННЫЙ БАГ: раньше здесь стояла синхронная `lambda u, c:
    ConversationHandler.END` — python-telegram-bot всегда делает `await
    self.callback(...)` для любого хендлера (включая fallback), а
    `await <int>` кидает `TypeError: object int can't be used in 'await'
    expression`. Падало у любого пользователя, набравшего /cancel во время
    добавления обязательства. Тот же баг был в admin.py и guild_manage.py.
    """
    if update.message:
        t = get_locale("ru")
        await update.message.reply_text(t.ACTION_CANCELLED)
    return ConversationHandler.END


def build_commit_add_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(commit_add_start, pattern=r"^commit_add$"),
            CommandHandler("add_commitment", commit_add_start),
        ],
        states={
            ADD_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, commit_add_got_title)],
            ADD_DESC: [MessageHandler(filters.TEXT, commit_add_got_desc)],
        },
        fallbacks=[CommandHandler("cancel", _cancel_conversation)],
        per_message=False,
    )
