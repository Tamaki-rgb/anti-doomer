from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, MessageHandler,
    CommandHandler, CallbackQueryHandler, filters,
)
from db.session import get_session
from bot.services import user_service, quest_service, guild_service
from bot.services.media_service import get_random_guild_gif
from bot.services.achievement_service import check_and_grant, check_hard_quest_achievements
from bot.locales import get_locale
from bot.utils.media import get_success_gif, get_fail_gif

Q_TITLE, Q_DESC, Q_DIFFICULTY, Q_DEADLINE = range(10, 14)
AWAIT_PROOF = 20


def _deadline_keyboard(t):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⏰ Через 1 день",   callback_data="dl:1d"),
         InlineKeyboardButton("⏰ Через 3 дня",   callback_data="dl:3d")],
        [InlineKeyboardButton("⏰ Через неделю",  callback_data="dl:7d"),
         InlineKeyboardButton("📅 Ввести вручную", callback_data="dl:custom")],
    ])


async def new_quest_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
    finally:
        db.close()

    if not user:
        await update.message.reply_text(get_locale("ru").NOT_REGISTERED, parse_mode="Markdown")
        return ConversationHandler.END
    if not user.active_guild_id:
        t = get_locale(user.language_code)
        await update.message.reply_text(t.NOT_IN_GUILD, parse_mode="Markdown")
        return ConversationHandler.END

    t = get_locale(user.language_code)
    context.user_data["lang"] = user.language_code

    # Шаблоны квестов
    templates = t.QUEST_TEMPLATES
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(tmpl, callback_data=f"tmpl:{tmpl}")]
        for tmpl in templates
    ])
    await update.message.reply_text(
        t.ASK_QUEST_TITLE, parse_mode="Markdown", reply_markup=keyboard)
    return Q_TITLE


async def got_quest_template(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    title = query.data.split(":", 1)[1]
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)

    if title == t.QUEST_TEMPLATES[-1]:  # "Другое..."
        await query.edit_message_text(
            "📜 Введи название квеста:", parse_mode="Markdown")
        return Q_TITLE

    context.user_data["quest_title"] = title
    await query.edit_message_text(t.ASK_QUEST_DESC, parse_mode="Markdown")
    return Q_DESC


async def got_quest_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["quest_title"] = update.message.text.strip()
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    await update.message.reply_text(t.ASK_QUEST_DESC, parse_mode="Markdown")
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
    await query.edit_message_text(
        t.ASK_QUEST_DEADLINE, parse_mode="Markdown",
        reply_markup=_deadline_keyboard(t))
    return Q_DEADLINE


async def got_deadline_preset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    preset = query.data.split(":")[1]
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)

    if preset == "custom":
        await query.edit_message_text(
            t.ASK_QUEST_DEADLINE_CUSTOM, parse_mode="Markdown")
        context.user_data["awaiting_custom_deadline"] = True
        return Q_DEADLINE

    days = {"1d": 1, "3d": 3, "7d": 7}[preset]
    deadline = datetime.now() + timedelta(days=days)
    context.user_data["deadline"] = deadline
    return await _save_quest(query.from_user.id, deadline, context, query=query)


async def got_deadline_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not context.user_data.get("awaiting_custom_deadline"):
        return Q_DEADLINE
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)
    try:
        deadline = datetime.strptime(update.message.text.strip(), "%d.%m.%Y %H:%M")
    except ValueError:
        await update.message.reply_text(t.INVALID_DATE_FORMAT, parse_mode="Markdown")
        return Q_DEADLINE
    if deadline <= datetime.now():
        await update.message.reply_text(t.DEADLINE_IN_PAST, parse_mode="Markdown")
        return Q_DEADLINE
    context.user_data["awaiting_custom_deadline"] = False
    return await _save_quest(update.effective_user.id, deadline, context, message=update.message)


async def _save_quest(user_id: int, deadline: datetime, context, query=None, message=None) -> int:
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
        guild_service.log_event(db, guild.id, "new_quest", user_id=user.id, quest_id=quest.id)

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
            await update.message.reply_text(get_locale("ru").NOT_REGISTERED, parse_mode="Markdown")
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


async def quest_result_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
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
            await context.bot.send_message(
                chat_id=guild.telegram_chat_id,
                text=t.GROUP_QUEST_FAILED.format(
                    hero_name=user.hero_name, quest_title=quest.title),
                parse_mode="Markdown",
            )
            gif = get_fail_gif()
            if gif:
                with open(gif, "rb") as f:
                    await context.bot.send_animation(chat_id=guild.telegram_chat_id, animation=f)
        finally:
            db.close()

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
        t = get_locale(user.language_code)

        quest_service.submit_for_review(db, quest, proof_type, proof_content)
        member_count = guild_service.get_member_count(db, guild.id)

        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton(t.VOTE_CONFIRM, callback_data=f"vote_yes:{quest.id}"),
            InlineKeyboardButton(t.VOTE_REJECT,  callback_data=f"vote_no:{quest.id}"),
        ]])

        msg = await context.bot.send_message(
            chat_id=guild.telegram_chat_id,
            text=t.GROUP_QUEST_PENDING_REVIEW.format(
                hero_name=user.hero_name, quest_title=quest.title),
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

    await update.message.reply_text(t.QUEST_SENT_FOR_REVIEW, parse_mode="Markdown")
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
        t = get_locale(voter.language_code if voter else "ru")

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

        guild = guild_service.get_guild_by_id(db, quest.guild_id)
        member_count = guild_service.get_member_count(db, guild.id)
        votes_needed = 1 if member_count < 3 else 2
        yes_votes, no_votes = quest_service.count_votes(db, quest_id)
        author = user_service.get_user_by_telegram_id(db, quest.user.telegram_user_id)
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

            # Проверяем достижения
            new_achievements = check_and_grant(db, author)
            new_achievements += check_hard_quest_achievements(db, author)

            await context.bot.send_message(
                chat_id=guild.telegram_chat_id,
                text=author_t.GROUP_QUEST_COMPLETED.format(
                    hero_name=author.hero_name, quest_title=quest.title,
                    points=quest.reward_points, xp=quest.xp_reward,
                    streak=author.current_streak,
                    level=author.level, level_name=level_name,
                ),
                parse_mode="Markdown",
            )

            gif = get_success_gif()
            if gif:
                with open(gif, "rb") as f:
                    await context.bot.send_animation(chat_id=guild.telegram_chat_id, animation=f)

            await context.bot.send_message(
                chat_id=author.telegram_user_id,
                text=author_t.QUEST_COMPLETED_PRIVATE.format(
                    hero_name=author.hero_name, quest_title=quest.title,
                    points=quest.reward_points, xp=quest.xp_reward,
                    streak=author.current_streak,
                    level=author.level, level_name=level_name,
                ),
                parse_mode="Markdown",
            )

            # Отправляем уведомления о достижениях
            for code in new_achievements:
                ach = author_t.ACHIEVEMENTS_CATALOG.get(code)
                if ach:
                    await context.bot.send_message(
                        chat_id=author.telegram_user_id,
                        text=author_t.ACHIEVEMENT_UNLOCKED_PRIVATE.format(
                            icon=ach["icon"], name=ach["name"],
                            description=ach["description"],
                        ),
                        parse_mode="Markdown",
                    )
                    await context.bot.send_message(
                        chat_id=guild.telegram_chat_id,
                        text=author_t.ACHIEVEMENT_UNLOCKED_GROUP.format(
                            hero_name=author.hero_name,
                            icon=ach["icon"], name=ach["name"],
                        ),
                        parse_mode="Markdown",
                    )
                    guild_service.log_event(db, guild.id, "achievement", user_id=author.id)

        elif no_votes >= votes_needed:
            quest_service.reject_quest(db, quest)
            user_service.increment_failed(db, author)
            guild_service.log_event(db, guild.id, "quest_rejected",
                                    user_id=author.id, quest_id=quest.id)
            await context.bot.send_message(
                chat_id=guild.telegram_chat_id,
                text=author_t.GROUP_QUEST_REJECTED.format(
                    hero_name=author.hero_name, quest_title=quest.title),
                parse_mode="Markdown",
            )
            await context.bot.send_message(
                chat_id=author.telegram_user_id,
                text=author_t.QUEST_REJECTED_PRIVATE, parse_mode="Markdown",
            )
    finally:
        db.close()


async def menu_new_quest_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await new_quest_start(update, context)


def build_quest_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📜 Новый квест$"), new_quest_start)],
        states={
            Q_TITLE: [
                CallbackQueryHandler(got_quest_template, pattern=r"^tmpl:"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, got_quest_title),
            ],
            Q_DESC:       [MessageHandler(filters.TEXT, got_quest_desc)],
            Q_DIFFICULTY: [CallbackQueryHandler(got_difficulty, pattern=r"^diff:")],
            Q_DEADLINE: [
                CallbackQueryHandler(got_deadline_preset, pattern=r"^dl:"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, got_deadline_text),
            ],
            AWAIT_PROOF: [MessageHandler(
                filters.TEXT | filters.PHOTO | filters.Document.ALL, got_proof)],
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
        per_message=False,
    )


def build_quest_result_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(quest_result_callback, pattern=r"^quest_(done|fail):\d+$"),
        ],
        states={
            AWAIT_PROOF: [MessageHandler(
                filters.TEXT | filters.PHOTO | filters.Document.ALL, got_proof)],
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
        per_message=False,
    )
