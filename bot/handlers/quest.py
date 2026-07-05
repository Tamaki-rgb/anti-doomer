from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, MessageHandler,
    CommandHandler, CallbackQueryHandler, filters,
)
from db.session import get_session
from bot.services import user_service, quest_service, guild_service
from bot.services.guild_service import get_votes_needed
from bot.services.achievement_service import check_and_grant, check_hard_quest_achievements
from bot.services.media_service import get_random_guild_gif
from bot.locales import get_locale
from bot.utils.media import send_guild_gif
from bot.config import TIMEZONE

Q_TITLE, Q_DESC, Q_DIFFICULTY, Q_DEADLINE = range(10, 14)
AWAIT_PROOF = 20

CANCEL_KEYBOARD = InlineKeyboardMarkup([[
    InlineKeyboardButton("❌ Отменить создание квеста", callback_data="quest_cancel")
]])


def get_tz():
    try:
        return ZoneInfo(TIMEZONE)
    except Exception:
        return ZoneInfo("UTC")


def now_local():
    """Текущее время в часовом поясе сервера конфига."""
    return datetime.now(tz=get_tz()).replace(tzinfo=None)


def deadline_from_days(days: int) -> datetime:
    """Дедлайн через N дней от текущего LOCAL времени."""
    return now_local() + timedelta(days=days)


async def cancel_quest_creation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("❌ Создание квеста отменено.")
    context.user_data.clear()
    return ConversationHandler.END


async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("❌ Действие отменено.")
    context.user_data.clear()
    return ConversationHandler.END


async def new_quest_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                get_locale("ru").NOT_REGISTERED, parse_mode="Markdown")
            return ConversationHandler.END
        if not user.active_guild_id:
            t = get_locale(user.language_code)
            await update.message.reply_text(t.NOT_IN_GUILD, parse_mode="Markdown")
            return ConversationHandler.END
        lang = user.language_code
    finally:
        db.close()

    t = get_locale(lang)
    context.user_data["lang"] = lang

    templates = t.QUEST_TEMPLATES
    buttons = [
        [InlineKeyboardButton(tmpl, callback_data=f"tmpl:{tmpl}")]
        for tmpl in templates
    ]
    buttons.append([InlineKeyboardButton("❌ Отменить", callback_data="quest_cancel")])

    await update.message.reply_text(
        t.ASK_QUEST_TITLE, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons))
    return Q_TITLE


async def got_quest_template(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    title = query.data.split(":", 1)[1]

    if title == t.QUEST_TEMPLATES[-1]:
        await query.edit_message_text(
            "📜 Введи название квеста:",
            reply_markup=CANCEL_KEYBOARD)
        return Q_TITLE

    context.user_data["quest_title"] = title
    await query.edit_message_text(
        t.ASK_QUEST_DESC, parse_mode="Markdown",
        reply_markup=CANCEL_KEYBOARD)
    return Q_DESC


async def got_quest_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["quest_title"] = update.message.text.strip()
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    await update.message.reply_text(
        t.ASK_QUEST_DESC, parse_mode="Markdown",
        reply_markup=CANCEL_KEYBOARD)
    return Q_DESC


async def got_quest_desc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    context.user_data["quest_desc"] = None if text == "/skip" else text
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🟢 Легко (+10)", callback_data="diff:easy"),
         InlineKeyboardButton("🟡 Средне (+20)", callback_data="diff:medium")],
        [InlineKeyboardButton("🔴 Сложно (+40)", callback_data="diff:hard")],
        [InlineKeyboardButton("❌ Отменить", callback_data="quest_cancel")],
    ])
    await update.message.reply_text(
        t.ASK_QUEST_DIFFICULTY, parse_mode="Markdown", reply_markup=keyboard)
    return Q_DIFFICULTY


async def got_difficulty(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    context.user_data["difficulty"] = query.data.split(":")[1]
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⏰ Через 1 день",  callback_data="dl:1d"),
         InlineKeyboardButton("⏰ Через 3 дня",  callback_data="dl:3d")],
        [InlineKeyboardButton("⏰ Через неделю", callback_data="dl:7d"),
         InlineKeyboardButton("📅 Ввести вручную", callback_data="dl:custom")],
        [InlineKeyboardButton("❌ Отменить", callback_data="quest_cancel")],
    ])
    await query.edit_message_text(
        t.ASK_QUEST_DEADLINE, parse_mode="Markdown", reply_markup=keyboard)
    return Q_DEADLINE


async def got_deadline_preset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    preset = query.data.split(":")[1]
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)

    if preset == "custom":
        await query.edit_message_text(
            t.ASK_QUEST_DEADLINE_CUSTOM, parse_mode="Markdown",
            reply_markup=CANCEL_KEYBOARD)
        context.user_data["awaiting_custom_deadline"] = True
        return Q_DEADLINE

    days_map = {"1d": 1, "3d": 3, "7d": 7}
    deadline = deadline_from_days(days_map[preset])
    return await _save_quest(query.from_user.id, deadline, context, query=query)


async def got_deadline_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not context.user_data.get("awaiting_custom_deadline"):
        return Q_DEADLINE

    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    text = update.message.text.strip()

    # Пробуем несколько форматов
    deadline = None
    formats = ["%d.%m.%Y %H:%M", "%d.%m.%Y", "%d/%m/%Y %H:%M", "%d/%m/%Y"]
    for fmt in formats:
        try:
            deadline = datetime.strptime(text, fmt)
            # Если формат без времени — ставим конец дня
            if fmt in ("%d.%m.%Y", "%d/%m/%Y"):
                deadline = deadline.replace(hour=23, minute=59)
            break
        except ValueError:
            continue

    if not deadline:
        await update.message.reply_text(
            t.INVALID_DATE_FORMAT, parse_mode="Markdown",
            reply_markup=CANCEL_KEYBOARD)
        return Q_DEADLINE

    if deadline <= now_local():
        await update.message.reply_text(
            t.DEADLINE_IN_PAST, parse_mode="Markdown",
            reply_markup=CANCEL_KEYBOARD)
        return Q_DEADLINE

    context.user_data["awaiting_custom_deadline"] = False
    return await _save_quest(
        update.effective_user.id, deadline, context, message=update.message)


async def _save_quest(user_id: int, deadline: datetime, context,
                      query=None, message=None) -> int:
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    db = get_session()
    try:
        user  = user_service.get_user_by_telegram_id(db, user_id)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        diff  = context.user_data["difficulty"]
        quest = quest_service.create_quest(
            db=db, user_id=user.id, guild_id=guild.id,
            title=context.user_data["quest_title"],
            difficulty=diff, deadline=deadline,
            description=context.user_data.get("quest_desc"),
        )
        guild_service.log_event(
            db, guild.id, "new_quest", user_id=user.id, quest_id=quest.id)

        await context.bot.send_message(
            chat_id=guild.telegram_chat_id,
            text=t.GROUP_NEW_QUEST.format(
                hero_name=user.hero_name, quest_title=quest.title,
                difficulty=t.DIFFICULTY_LABELS[diff],
                points=quest.reward_points, xp=quest.xp_reward,
                deadline=deadline.strftime("%d.%m.%Y %H:%M"),
            ),
            parse_mode="Markdown",
        )
        text_out = t.QUEST_CREATED.format(
            quest_title=quest.title, difficulty=t.DIFFICULTY_LABELS[diff],
            points=quest.reward_points, xp=quest.xp_reward,
            deadline=deadline.strftime("%d.%m.%Y %H:%M"),
        )
    finally:
        db.close()

    if query:
        await query.edit_message_text(text_out, parse_mode="Markdown")
    elif message:
        await message.reply_text(text_out, parse_mode="Markdown")
    return ConversationHandler.END


async def my_quests(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                get_locale("ru").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        quests = quest_service.get_active_quests(db, user.id)
    finally:
        db.close()

    if not quests:
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("📜 Создать квест", callback_data="menu:new_quest")
        ]])
        await update.message.reply_text(
            t.NO_ACTIVE_QUESTS, parse_mode="Markdown", reply_markup=keyboard)
        return

    text = "🗡 *Твои активные квесты:*\n\n"
    for q in quests:
        icon = "📋" if q.status == "pending_review" else "⚔️"
        text += (
            f"{icon} *{q.title}*\n"
            f"  {t.DIFFICULTY_LABELS[q.difficulty]} | "
            f"+{q.reward_points} реп | +{q.xp_reward} XP | "
            f"до {q.deadline.strftime('%d.%m %H:%M')}\n\n"
        )
    await update.message.reply_text(text, parse_mode="Markdown")


async def quest_result_callback(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    action, quest_id_str = query.data.split(":")
    quest_id = int(quest_id_str)
    context.user_data["pending_quest_id"] = quest_id

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "ru")
    finally:
        db.close()

    if action == "quest_done":
        await query.edit_message_text(t.ASK_PROOF, parse_mode="Markdown")
        return AWAIT_PROOF
    else:
        db = get_session()
        try:
            user  = user_service.get_user_by_telegram_id(db, query.from_user.id)
            quest = quest_service.get_quest_by_id(db, quest_id)
            guild = guild_service.get_guild_by_id(db, user.active_guild_id)
            quest_service.fail_quest(db, quest)
            user_service.increment_failed(db, user)
            guild_service.log_event(db, guild.id, "quest_failed",
                                    user_id=user.id, quest_id=quest.id)
            guild_service.reset_win_streak(db, guild)
            chat_id = guild.telegram_chat_id
            hero_name = user.hero_name
            quest_title = quest.title
            guild_id = guild.id
        finally:
            db.close()

        support_keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("💪 Поддержать", callback_data=f"support_cheer:{quest_id}:0")
        ]])
        await context.bot.send_message(
            chat_id=chat_id,
            text=t.GROUP_QUEST_FAILED.format(
                hero_name=hero_name, quest_title=quest_title),
            parse_mode="Markdown",
            reply_markup=support_keyboard,
        )
        await send_guild_gif(context.bot, chat_id, "fail", guild_id)
        await query.edit_message_text(t.QUEST_FAILED_PRIVATE, parse_mode="Markdown")
        return ConversationHandler.END


async def got_proof(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    quest_id = context.user_data.get("pending_quest_id")
    if not quest_id:
        await update.message.reply_text(get_locale("ru").ERROR_GENERIC)
        return ConversationHandler.END

    if update.message.photo:
        proof_type, proof_content = "photo", update.message.photo[-1].file_id
    elif update.message.document:
        proof_type, proof_content = "document", update.message.document.file_id
    else:
        proof_type, proof_content = "text", update.message.text

    db = get_session()
    try:
        user  = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        t     = get_locale(user.language_code)

        quest_service.submit_for_review(db, quest, proof_type, proof_content)
        votes_needed = get_votes_needed(db, guild.id, quest.difficulty)

        keyboard = build_vote_keyboard(quest.id, 0, 0, votes_needed, t)

        pending_text = (
            t.GROUP_QUEST_PENDING_REVIEW.format(
                hero_name=user.hero_name, quest_title=quest.title)
            + f"\n\n_Нужно голосов для подтверждения: {votes_needed}_"
        )

        msg = await context.bot.send_message(
            chat_id=guild.telegram_chat_id,
            text=pending_text,
            parse_mode="Markdown", reply_markup=keyboard,
        )

        if proof_type == "photo":
            await context.bot.send_photo(
                chat_id=guild.telegram_chat_id, photo=proof_content,
                caption=f"Доказательство от {user.hero_name}"
            )
        elif proof_type == "document":
            await context.bot.send_document(
                chat_id=guild.telegram_chat_id, document=proof_content,
                caption=f"Доказательство от {user.hero_name}"
            )

        quest_service.set_vote_message_id(db, quest, msg.message_id)
        guild_service.log_event(db, guild.id, "quest_pending",
                                user_id=user.id, quest_id=quest.id)
    finally:
        db.close()

    await update.message.reply_text(
        t.QUEST_SENT_FOR_REVIEW, parse_mode="Markdown")
    return ConversationHandler.END


async def handle_vote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    action, quest_id_str = query.data.split(":")
    quest_id = int(quest_id_str)
    vote = action == "vote_yes"

    db = get_session()
    try:
        voter = user_service.get_user_by_telegram_id(db, query.from_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        t     = get_locale(voter.language_code if voter else "ru")

        if not voter or not quest:
            await query.answer(t.ERROR_GENERIC, show_alert=True)
            return
        if voter.id == quest.user_id:
            await query.answer(t.VOTE_OWN_QUEST, show_alert=True)
            return
        result = quest_service.add_vote(db, quest_id, voter.id, vote)
        if result is None:
            await query.answer(t.VOTE_ALREADY, show_alert=True)
            return

        await query.answer(t.VOTE_REGISTERED)

        guild        = guild_service.get_guild_by_id(db, quest.guild_id)
        votes_needed = get_votes_needed(db, guild.id, quest.difficulty)
        yes_votes, no_votes = quest_service.count_votes(db, quest_id)

        # Обновляем прогресс-бар в сообщении после каждого голоса
        author_t_for_bar = get_locale(quest.user.language_code if quest.user else "ru")
        new_keyboard = build_vote_keyboard(quest_id, yes_votes, no_votes, votes_needed, author_t_for_bar)
        try:
            if quest.vote_message_id:
                await context.bot.edit_message_reply_markup(
                    chat_id=guild.telegram_chat_id,
                    message_id=quest.vote_message_id,
                    reply_markup=new_keyboard,
                )
        except Exception:
            pass
        author   = user_service.get_user_by_telegram_id(
            db, quest.user.telegram_user_id)
        author_t = get_locale(author.language_code)

        if yes_votes >= votes_needed:
            quest_service.complete_quest(db, quest)
            author = user_service.add_reputation_and_xp(
                db, author, quest.reward_points, quest.xp_reward)
            author = user_service.update_streak(db, author)

            level_name = author_t.get_level_name(author.level)
            title_str  = author_t.get_title(author.reputation)

            guild_service.log_event(db, guild.id, "quest_completed",
                                    user_id=author.id, quest_id=quest.id)

            new_achievements  = check_and_grant(db, author)
            new_achievements += check_hard_quest_achievements(db, author)

            # Серия побед
            new_streak = guild_service.increment_win_streak(db, guild)

            # Сохраняем данные до закрытия сессии
            guild_chat    = guild.telegram_chat_id
            guild_id      = guild.id
            author_tg_id  = author.telegram_user_id
            author_name   = author.hero_name
            quest_title   = quest.title
            rep_pts       = quest.reward_points
            xp_pts        = quest.xp_reward
            streak        = author.current_streak
            level         = author.level
            achievements  = new_achievements[:]
        elif no_votes >= votes_needed:
            quest_service.reject_quest(db, quest)
            user_service.increment_failed(db, author)
            guild_service.log_event(db, guild.id, "quest_rejected",
                                    user_id=author.id, quest_id=quest.id)
            guild_chat   = guild.telegram_chat_id
            guild_id     = guild.id
            author_tg_id = author.telegram_user_id
            author_name  = author.hero_name
            quest_title  = quest.title
            yes_votes    = -1  # флаг что это reject
        else:
            return
    finally:
        db.close()

    if yes_votes == -1:
        # Квест отклонён
        await context.bot.send_message(
            chat_id=guild_chat,
            text=author_t.GROUP_QUEST_REJECTED.format(
                hero_name=author_name, quest_title=quest_title),
            parse_mode="Markdown",
        )
        await context.bot.send_message(
            chat_id=author_tg_id,
            text=author_t.QUEST_REJECTED_PRIVATE, parse_mode="Markdown",
        )
        return

    # Квест подтверждён
    await context.bot.send_message(
        chat_id=guild_chat,
        text=author_t.GROUP_QUEST_COMPLETED.format(
            hero_name=author_name, quest_title=quest_title,
            points=rep_pts, xp=xp_pts,
            streak=streak, level=level, level_name=level_name,
        ),
        parse_mode="Markdown",
    )

    # GIF — праздничная каждые 5 побед, иначе обычная
    if new_streak % 5 == 0:
        db2 = get_session()
        try:
            cel_file_id = get_random_guild_gif(db2, guild_id, "celebration")
        finally:
            db2.close()
        if cel_file_id:
            await context.bot.send_animation(
                chat_id=guild_chat, animation=cel_file_id,
                caption=f"🎉 *{new_streak} побед подряд! Гильдия на огне!*",
                parse_mode="Markdown",
            )
        else:
            await send_guild_gif(context.bot, guild_chat, "success", guild_id)
    else:
        await send_guild_gif(context.bot, guild_chat, "success", guild_id)

    await context.bot.send_message(
        chat_id=author_tg_id,
        text=author_t.QUEST_COMPLETED_PRIVATE.format(
            hero_name=author_name, quest_title=quest_title,
            points=rep_pts, xp=xp_pts,
            streak=streak, level=level, level_name=level_name,
        ),
        parse_mode="Markdown",
    )

    # Достижения и автовыдача карточек
    db3 = get_session()
    try:
        for code in achievements:
            ach = author_t.ACHIEVEMENTS_CATALOG.get(code)
            if ach:
                await context.bot.send_message(
                    chat_id=author_tg_id,
                    text=author_t.ACHIEVEMENT_UNLOCKED_PRIVATE.format(
                        icon=ach["icon"], name=ach["name"],
                        description=ach["description"],
                    ),
                    parse_mode="Markdown",
                )
                await context.bot.send_message(
                    chat_id=guild_chat,
                    text=author_t.ACHIEVEMENT_UNLOCKED_GROUP.format(
                        hero_name=author_name,
                        icon=ach["icon"], name=ach["name"],
                    ),
                    parse_mode="Markdown",
                )
                guild_service.log_event(db3, guild_id, "achievement",
                                        user_id=None)

        # Автовыдача карточки "beginning" за первый квест
        if "first_quest" in achievements:
            try:
                from bot.services.title_service import grant_card, get_card_info
                card_info = get_card_info(db3, "beginning")
                if card_info:
                    db_user = user_service.get_user_by_telegram_id(db3, author_tg_id)
                    result  = grant_card(db3, db_user.id, "beginning")
                    if result:
                        await context.bot.send_photo(
                            chat_id=author_tg_id,
                            photo=card_info.image_file_id,
                            caption=(
                                f"🎴 *Карточка «{card_info.name}» добавлена в коллекцию!*\n\n"
                                f"Выбери её активной: /my_cards"
                            ),
                            parse_mode="Markdown",
                        )
            except Exception:
                pass
    finally:
        db3.close()


async def menu_new_quest_callback(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    return await new_quest_start(update, context)


def build_quest_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^📜 Новый квест$"), new_quest_start),
        ],
        states={
            Q_TITLE: [
                CallbackQueryHandler(got_quest_template, pattern=r"^tmpl:"),
                CallbackQueryHandler(cancel_quest_creation, pattern=r"^quest_cancel$"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, got_quest_title),
            ],
            Q_DESC: [
                CallbackQueryHandler(cancel_quest_creation, pattern=r"^quest_cancel$"),
                MessageHandler(filters.TEXT, got_quest_desc),
            ],
            Q_DIFFICULTY: [
                CallbackQueryHandler(got_difficulty, pattern=r"^diff:"),
                CallbackQueryHandler(cancel_quest_creation, pattern=r"^quest_cancel$"),
            ],
            Q_DEADLINE: [
                CallbackQueryHandler(got_deadline_preset, pattern=r"^dl:"),
                CallbackQueryHandler(cancel_quest_creation, pattern=r"^quest_cancel$"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, got_deadline_text),
            ],
            AWAIT_PROOF: [
                MessageHandler(
                    filters.TEXT | filters.PHOTO | filters.Document.ALL,
                    got_proof)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_command)],
        per_message=False,
    )


def build_quest_result_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                quest_result_callback, pattern=r"^quest_(done|fail):\d+$"),
        ],
        states={
            AWAIT_PROOF: [
                MessageHandler(
                    filters.TEXT | filters.PHOTO | filters.Document.ALL,
                    got_proof)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_command)],
        per_message=False,
    )


# ── Вспомогательные функции для голосования ─────────────────

def make_progress_bar(current: int, total: int, width: int = 8) -> str:
    filled = int(width * current / total) if total > 0 else 0
    return "█" * filled + "░" * (width - filled)


def build_vote_keyboard(quest_id: int, yes: int, no: int,
                        votes_needed: int, t) -> InlineKeyboardMarkup:
    yes_bar = make_progress_bar(yes, votes_needed)
    no_bar  = make_progress_bar(no,  votes_needed)
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            f"✅ {yes_bar} {yes}/{votes_needed}",
            callback_data=f"vote_yes:{quest_id}"
        ),
        InlineKeyboardButton(
            f"❌ {no_bar} {no}/{votes_needed}",
            callback_data=f"vote_no:{quest_id}"
        ),
    ]])


async def handle_support_cheer(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Кнопка 💪 Поддержать при провале.
    Только первый нажавший активирует support GIF.
    callback_data: support_cheer:{quest_id}:{activated}
    """
    query = update.callback_query
    parts = query.data.split(":")
    quest_id  = int(parts[1])
    activated = int(parts[2])

    if activated == 1:
        await query.answer("💪 Поддержка уже была отправлена!", show_alert=False)
        return

    await query.answer("💪 Ты поддержал товарища!")

    db = get_session()
    try:
        voter = user_service.get_user_by_telegram_id(db, query.from_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        if not quest:
            return
        guild = guild_service.get_guild_by_id(db, quest.guild_id)
        chat_id  = guild.telegram_chat_id
        guild_id = guild.id
        voter_name = voter.hero_name if voter else "Участник"
    finally:
        db.close()

    # Помечаем кнопку как использованную
    used_keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(
            f"💪 {voter_name} поддержал!",
            callback_data=f"support_cheer:{quest_id}:1"
        )
    ]])
    try:
        await query.edit_message_reply_markup(reply_markup=used_keyboard)
    except Exception:
        pass

    # Отправляем support GIF
    await send_guild_gif(context.bot, chat_id, "support", guild_id)
