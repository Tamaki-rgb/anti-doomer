import math
import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, MessageHandler,
    CommandHandler, CallbackQueryHandler, filters,
)
from db.session import get_session
from bot.services import user_service, quest_service, guild_service
from bot.services.guild_service import get_votes_needed
from bot.services.auto_rewards import check_quest_rewards, check_leaderboard_rewards
from bot.locales import get_locale, menu_regex

logger = logging.getLogger(__name__)
from bot.utils.media import send_guild_gif
from bot.services.media_service import get_random_guild_gif

Q_TITLE, Q_DESC, Q_DIFFICULTY, Q_DEADLINE = range(10, 14)
AWAIT_PROOF = 20

# Лимиты размера доказательств выполнения квеста (в байтах).
# file_id пересылается гильдии через Telegram-серверы напрямую,
# так что 20МБ-лимит на скачивание ботом файлов тут не мешает —
# лимиты ниже это просто разумные бизнес-ограничения.
MAX_PROOF_PHOTO_BYTES    = 10 * 1024 * 1024   # 10 МБ
MAX_PROOF_VIDEO_BYTES    = 50 * 1024 * 1024   # 50 МБ
MAX_PROOF_DOCUMENT_BYTES = 20 * 1024 * 1024   # 20 МБ

# CANCEL_KB строится динамически localized_cancel_kb(t), см. ниже


def format_deadline_label(deadline: datetime, now: datetime = None, t=None) -> str:
    t = t or get_locale("en")
    current_time = now or datetime.utcnow()
    delta = deadline - current_time
    if delta.total_seconds() <= 0:
        return t.DEADLINE_IN_HOURS_0

    total_hours = math.ceil(delta.total_seconds() / 3600)
    if total_hours < 24:
        return t.DEADLINE_IN_HOURS.format(hours=total_hours)

    total_days = math.ceil(delta.total_seconds() / 86400)
    return t.DEADLINE_IN_DAYS.format(days=total_days)


def localized_cancel_kb(t) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(t.BTN_CANCEL, callback_data="quest_cancel")
    ]])


async def cancel_quest_creation(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    t = get_locale(context.user_data.get("lang", "en"))
    await query.edit_message_text(t.QUEST_CREATION_CANCELLED)
    context.user_data.clear()
    return ConversationHandler.END


async def cancel_command(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    t = get_locale(context.user_data.get("lang", "en"))
    await update.message.reply_text(t.ACTION_CANCELLED)
    context.user_data.clear()
    return ConversationHandler.END


def make_progress_bar(current: int, total: int, width: int = 8) -> str:
    filled = int(width * current / total) if total > 0 else 0
    return "█" * filled + "░" * (width - filled)


def build_vote_keyboard(quest_id: int, yes: int, no: int,
                        votes_needed: int) -> InlineKeyboardMarkup:
    yes_bar = make_progress_bar(yes, votes_needed)
    no_bar  = make_progress_bar(no,  votes_needed)
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            f"✅ {yes_bar} {yes}/{votes_needed}",
            callback_data=f"vote_yes:{quest_id}"),
        InlineKeyboardButton(
            f"❌ {no_bar} {no}/{votes_needed}",
            callback_data=f"vote_no:{quest_id}"),
    ]])


# ── Создание квеста ──────────────────────────────────────────

async def new_quest_start(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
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

    buttons = [
        [InlineKeyboardButton(tmpl, callback_data=f"tmpl:{tmpl}")]
        for tmpl in t.QUEST_TEMPLATES
    ]
    buttons.append([InlineKeyboardButton(t.BTN_CANCEL, callback_data="quest_cancel")])
    await update.message.reply_text(
        t.ASK_QUEST_TITLE, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons))
    return Q_TITLE


async def got_quest_template(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get("lang", "ru")
    t    = get_locale(lang)
    title = query.data.split(":", 1)[1]
    if title == t.QUEST_TEMPLATES[-1]:
        await query.edit_message_text(
            t.ASK_QUEST_TITLE_PLAIN,
            reply_markup=localized_cancel_kb(t))
        return Q_TITLE
    context.user_data["quest_title"] = title
    await query.edit_message_text(
        t.ASK_QUEST_DESC, parse_mode="Markdown", reply_markup=localized_cancel_kb(t))
    return Q_DESC


async def got_quest_title(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["quest_title"] = update.message.text.strip()
    t = get_locale(context.user_data.get("lang", "ru"))
    await update.message.reply_text(
        t.ASK_QUEST_DESC, parse_mode="Markdown", reply_markup=localized_cancel_kb(t))
    return Q_DESC


async def got_quest_desc(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    context.user_data["quest_desc"] = None if text == "/skip" else text
    t = get_locale(context.user_data.get("lang", "ru"))
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.DIFF_EASY_BTN, callback_data="diff:easy"),
         InlineKeyboardButton(t.DIFF_MEDIUM_BTN, callback_data="diff:medium")],
        [InlineKeyboardButton(t.DIFF_HARD_BTN, callback_data="diff:hard")],
        [InlineKeyboardButton(t.BTN_CANCEL, callback_data="quest_cancel")],
    ])
    await update.message.reply_text(
        t.ASK_QUEST_DIFFICULTY, parse_mode="Markdown", reply_markup=keyboard)
    return Q_DIFFICULTY


async def got_difficulty(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    context.user_data["difficulty"] = query.data.split(":")[1]
    t = get_locale(context.user_data.get("lang", "ru"))

    # Относительный выбор срока — время считается от момента нажатия
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.DL_1H_BTN, callback_data="dl:1h"),
         InlineKeyboardButton(t.DL_3H_BTN, callback_data="dl:3h"),
         InlineKeyboardButton(t.DL_6H_BTN, callback_data="dl:6h")],
        [InlineKeyboardButton(t.DL_1D_BTN, callback_data="dl:1d"),
         InlineKeyboardButton(t.DL_2D_BTN, callback_data="dl:2d"),
         InlineKeyboardButton(t.DL_3D_BTN, callback_data="dl:3d")],
        [InlineKeyboardButton(t.DL_7D_BTN, callback_data="dl:7d"),
         InlineKeyboardButton(t.DL_14D_BTN, callback_data="dl:14d"),
         InlineKeyboardButton(t.DL_CUSTOM_BTN, callback_data="dl:custom")],
        [InlineKeyboardButton(t.BTN_CANCEL, callback_data="quest_cancel")],
    ])
    await query.edit_message_text(
        t.ASK_QUEST_DEADLINE, parse_mode="Markdown", reply_markup=keyboard)
    # Запоминаем timestamp нажатия для точного расчёта
    context.user_data["deadline_base"] = datetime.utcnow()
    return Q_DEADLINE


async def got_deadline_preset(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    preset = query.data.split(":")[1]
    t = get_locale(context.user_data.get("lang", "ru"))

    if preset == "custom":
        await query.edit_message_text(
            t.ASK_CUSTOM_DEADLINE,
            parse_mode="Markdown",
            reply_markup=localized_cancel_kb(t))
        context.user_data["awaiting_custom"] = True
        return Q_DEADLINE

    # Считаем от момента нажатия
    base = context.user_data.get("deadline_base", datetime.utcnow())
    deltas = {
        "1h": timedelta(hours=1),   "3h": timedelta(hours=3),
        "6h": timedelta(hours=6),   "1d": timedelta(days=1),
        "2d": timedelta(days=2),    "3d": timedelta(days=3),
        "7d": timedelta(days=7),    "14d": timedelta(days=14),
    }
    deadline = base + deltas.get(preset, timedelta(days=1))
    return await _save_quest(
        query.from_user.id, deadline, context, query=query)


async def got_deadline_custom(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not context.user_data.get("awaiting_custom"):
        return Q_DEADLINE

    t    = get_locale(context.user_data.get("lang", "ru"))
    text = update.message.text.strip().lower()
    base = context.user_data.get("deadline_base", datetime.utcnow())

    delta = None
    # Парсим форматы: 3д, 3d, 12ч, 12h, 2н, 2w
    import re
    m = re.match(r"^(\d+)\s*([дdчhнw])$", text.replace(" ", ""))
    if m:
        n, unit = int(m.group(1)), m.group(2)
        if unit in ("ч", "h"):
            delta = timedelta(hours=n)
        elif unit in ("д", "d"):
            delta = timedelta(days=n)
        elif unit in ("н", "w"):
            delta = timedelta(weeks=n)

    if not delta or delta.total_seconds() <= 0:
        await update.message.reply_text(
            t.DEADLINE_PARSE_ERROR,
            parse_mode="Markdown", reply_markup=localized_cancel_kb(t))
        return Q_DEADLINE

    if delta > timedelta(days=365):
        await update.message.reply_text(
            t.DEADLINE_TOO_LONG, reply_markup=localized_cancel_kb(t))
        return Q_DEADLINE

    context.user_data["awaiting_custom"] = False
    deadline = base + delta
    return await _save_quest(
        update.effective_user.id, deadline, context, message=update.message)


async def _save_quest(user_id: int, deadline: datetime, context,
                      query=None, message=None) -> int:
    lang = context.user_data.get("lang", "ru")
    t    = get_locale(lang)

    db = get_session()
    try:
        user  = user_service.get_user_by_telegram_id(db, user_id)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        diff  = context.user_data["difficulty"]

        # Вычисляем человекочитаемый срок
        deadline_str = format_deadline_label(deadline, t=t)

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
                hero_name=user_service.get_display_name(user), quest_title=quest.title,
                difficulty=t.DIFFICULTY_LABELS[diff],
                points=quest.reward_points, xp=quest.xp_reward,
                deadline=deadline_str,
            ),
            parse_mode="Markdown",
        )
        text_out = t.QUEST_CREATED.format(
            quest_title=quest.title, difficulty=t.DIFFICULTY_LABELS[diff],
            points=quest.reward_points, xp=quest.xp_reward,
            deadline=deadline_str,
        )
    finally:
        db.close()

    if query:
        await query.edit_message_text(text_out, parse_mode="Markdown")
    elif message:
        await message.reply_text(text_out, parse_mode="Markdown")
    return ConversationHandler.END


# ── Мои квесты ───────────────────────────────────────────────

async def my_quests(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return
        t      = get_locale(user.language_code)
        quests = quest_service.get_active_quests(db, user.id)
    finally:
        db.close()

    if not quests:
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton(t.CREATE_QUEST_BTN,
                                 callback_data="menu:new_quest")
        ]])
        await update.message.reply_text(
            t.NO_ACTIVE_QUESTS, parse_mode="Markdown", reply_markup=keyboard)
        return

    now  = datetime.utcnow()
    text = t.MY_QUESTS_HEADER
    buttons = []
    for q in quests:
        icon  = "📋" if q.status == "pending_review" else "⚔️"
        delta = q.deadline - now
        if delta.total_seconds() > 0:
            hours = int(delta.total_seconds() / 3600)
            if hours < 24:
                time_left = t.TIME_LEFT_HOURS.format(hours=hours)
            else:
                time_left = t.TIME_LEFT_DAYS.format(days=delta.days)
        else:
            time_left = t.TIME_OVERDUE
        text += (
            f"{icon} *{q.title}*\n"
            f"  {t.DIFFICULTY_LABELS[q.difficulty]} | "
            + t.QUEST_REP_XP_LINE.format(
                points=q.reward_points, xp=q.xp_reward, time_left=time_left)
        )
        # Досрочное завершение — доступно, пока квест не отправлен на проверку
        if q.status != "pending_review":
            short_title = q.title if len(q.title) <= 28 else q.title[:27] + "…"
            buttons.append([InlineKeyboardButton(
                t.FINISH_EARLY_BTN.format(title=short_title), callback_data=f"quest_done:{q.id}")])

    keyboard = InlineKeyboardMarkup(buttons) if buttons else None
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=keyboard)


# ── Результат квеста (дедлайн) ───────────────────────────────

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
        t    = get_locale(user.language_code if user else "ru")
    finally:
        db.close()

    if action == "quest_done":
        await query.edit_message_text(t.ASK_PROOF, parse_mode="Markdown")
        return AWAIT_PROOF

    # Провал
    db = get_session()
    try:
        user  = user_service.get_user_by_telegram_id(db, query.from_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        t     = get_locale(user.language_code)

        quest_service.fail_quest(db, quest)
        user_service.increment_failed(db, user)
        guild_service.reset_win_streak(db, guild)
        guild_service.log_event(db, guild.id, "quest_failed",
                                user_id=user.id, quest_id=quest.id)

        chat_id     = guild.telegram_chat_id
        guild_id    = guild.id
        hero_name   = user.hero_name
        quest_title = quest.title
    finally:
        db.close()

    support_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton(
            t.SUPPORT_BTN,
            callback_data=f"support_cheer:{quest_id}:0")
    ]])
    await context.bot.send_message(
        chat_id=chat_id,
        text=t.GROUP_QUEST_FAILED.format(
            hero_name=hero_name, quest_title=quest_title),
        parse_mode="Markdown",
        reply_markup=support_kb,
    )
    await send_guild_gif(context.bot, chat_id, "fail", guild_id)
    await query.edit_message_text(t.QUEST_FAILED_PRIVATE, parse_mode="Markdown")
    return ConversationHandler.END


# ── Доказательство ───────────────────────────────────────────

async def got_proof(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    quest_id = context.user_data.get("pending_quest_id")
    if not quest_id:
        await update.message.reply_text(get_locale("en").ERROR_GENERIC)
        return ConversationHandler.END

    # Определяем язык пользователя заранее — понадобится и для ошибки лимита
    db_lang = get_session()
    try:
        lang_user = user_service.get_user_by_telegram_id(db_lang, update.effective_user.id)
        t_early = get_locale(lang_user.language_code if lang_user else "ru")
    finally:
        db_lang.close()

    if update.message.photo:
        proof_type = "photo"
        proof_obj  = update.message.photo[-1]
        proof_content = proof_obj.file_id
        size_limit = MAX_PROOF_PHOTO_BYTES
        kind_label = t_early.PROOF_KIND_PHOTO
    elif update.message.video:
        proof_type = "video"
        proof_obj  = update.message.video
        proof_content = proof_obj.file_id
        size_limit = MAX_PROOF_VIDEO_BYTES
        kind_label = t_early.PROOF_KIND_VIDEO
    elif update.message.document:
        proof_type = "document"
        proof_obj  = update.message.document
        proof_content = proof_obj.file_id
        size_limit = MAX_PROOF_DOCUMENT_BYTES
        kind_label = t_early.PROOF_KIND_DOCUMENT
    else:
        proof_type, proof_content = "text", update.message.text
        proof_obj = None
        size_limit = None
        kind_label = None

    if proof_obj is not None and getattr(proof_obj, "file_size", None) and size_limit:
        if proof_obj.file_size > size_limit:
            await update.message.reply_text(
                t_early.PROOF_TOO_LARGE.format(
                    limit_mb=size_limit // (1024 * 1024), kind=kind_label),
                parse_mode="Markdown",
            )
            return AWAIT_PROOF

    db = get_session()
    try:
        user  = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        t     = get_locale(user.language_code)

        quest_service.submit_for_review(db, quest, proof_type, proof_content)
        votes_needed = get_votes_needed(db, guild.id, quest.difficulty)

        keyboard = build_vote_keyboard(quest.id, 0, 0, votes_needed)
        pending_text = (
            t.GROUP_QUEST_PENDING_REVIEW.format(
                hero_name=user_service.get_display_name(user), quest_title=quest.title)
            + t.NEED_VOTES_LINE.format(votes_needed=votes_needed)
        )
        msg = await context.bot.send_message(
            chat_id=guild.telegram_chat_id,
            text=pending_text,
            parse_mode="Markdown", reply_markup=keyboard,
        )
        if proof_type == "photo":
            await context.bot.send_photo(
                chat_id=guild.telegram_chat_id, photo=proof_content,
                caption=t.PROOF_FROM.format(hero_name=user.hero_name))
        elif proof_type == "video":
            await context.bot.send_video(
                chat_id=guild.telegram_chat_id, video=proof_content,
                caption=t.PROOF_FROM.format(hero_name=user.hero_name))
        elif proof_type == "document":
            await context.bot.send_document(
                chat_id=guild.telegram_chat_id, document=proof_content,
                caption=t.PROOF_FROM.format(hero_name=user.hero_name))

        quest_service.set_vote_message_id(db, quest, msg.message_id)
        guild_service.log_event(db, guild.id, "quest_pending",
                                user_id=user.id, quest_id=quest.id)
    finally:
        db.close()

    await update.message.reply_text(
        t.QUEST_SENT_FOR_REVIEW, parse_mode="Markdown")
    return ConversationHandler.END


# ── Голосование ──────────────────────────────────────────────

async def handle_vote(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    action, quest_id_str = query.data.split(":")
    quest_id = int(quest_id_str)
    vote     = action == "vote_yes"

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

        # Обновляем прогресс-бар
        new_kb = build_vote_keyboard(quest_id, yes_votes, no_votes, votes_needed)
        try:
            if quest.vote_message_id:
                await context.bot.edit_message_reply_markup(
                    chat_id=guild.telegram_chat_id,
                    message_id=quest.vote_message_id,
                    reply_markup=new_kb,
                )
        except Exception:
            pass

        author   = user_service.get_user_by_telegram_id(
            db, quest.user.telegram_user_id)
        author_t = get_locale(author.language_code)

        if yes_votes >= votes_needed:
            # Подтверждено
            quest_service.complete_quest(db, quest)
            author = user_service.add_reputation_and_xp(
                db, author, quest.reward_points, quest.xp_reward)
            author = user_service.update_streak(db, author)

            rewards     = check_quest_rewards(db, author, quest)
            lb_rewards  = check_leaderboard_rewards(db, guild.id)
            new_streak  = guild_service.increment_win_streak(db, guild)

            level_name  = author_t.get_level_name(author.level)
            guild_service.log_event(db, guild.id, "quest_completed",
                                    user_id=author.id, quest_id=quest.id)

            # Сохраняем до закрытия сессии
            guild_chat   = guild.telegram_chat_id
            guild_id     = guild.id
            author_tg_id = author.telegram_user_id
            author_name  = user_service.get_display_name(author)
            quest_title  = quest.title
            rep_pts      = quest.reward_points
            xp_pts       = quest.xp_reward
            streak       = author.current_streak
            level        = author.level

        elif no_votes >= votes_needed:
            # Отклонено
            quest_service.reject_quest(db, quest)
            user_service.increment_failed(db, author)
            guild_service.log_event(db, guild.id, "quest_rejected",
                                    user_id=author.id, quest_id=quest.id)
            guild_chat   = guild.telegram_chat_id
            author_tg_id = author.telegram_user_id
            author_name  = user_service.get_display_name(author)
            quest_title  = quest.title
            yes_votes    = -1  # флаг отклонения
        else:
            return
    finally:
        db.close()

    if yes_votes == -1:
        await context.bot.send_message(
            chat_id=guild_chat,
            text=author_t.GROUP_QUEST_REJECTED.format(
                hero_name=author_name, quest_title=quest_title),
            parse_mode="Markdown",
        )
        await context.bot.send_message(
            chat_id=author_tg_id,
            text=author_t.QUEST_REJECTED_PRIVATE, parse_mode="Markdown")
        return

    # Отправляем поздравление
    await context.bot.send_message(
        chat_id=guild_chat,
        text=author_t.GROUP_QUEST_COMPLETED.format(
            hero_name=author_name, quest_title=quest_title,
            points=rep_pts, xp=xp_pts, streak=streak,
            level=level, level_name=level_name,
        ),
        parse_mode="Markdown",
    )

    # GIF — праздничная каждые 5 побед
    db2 = get_session()
    try:
        if new_streak % 5 == 0:
            cel = get_random_guild_gif(db2, guild_id, "celebration")
            if cel:
                await context.bot.send_animation(
                    chat_id=guild_chat, animation=cel,
                    caption=author_t.STREAK_CELEBRATION.format(streak=new_streak),
                    parse_mode="Markdown")
            else:
                await send_guild_gif(context.bot, guild_chat, "success", guild_id)
        else:
            await send_guild_gif(context.bot, guild_chat, "success", guild_id)
    finally:
        db2.close()

    # Личное уведомление автора
    await context.bot.send_message(
        chat_id=author_tg_id,
        text=author_t.QUEST_COMPLETED_PRIVATE.format(
            hero_name=author_name, quest_title=quest_title,
            points=rep_pts, xp=xp_pts, streak=streak,
            level=level, level_name=level_name,
        ),
        parse_mode="Markdown",
    )

    # Новые титулы
    # Собираем уведомления об автонаградах и отправляем одним сообщением
    title_rewards = rewards.get("titles", [])
    card_rewards  = rewards.get("cards", [])
    titles = [t["name"] for t in title_rewards]
    cards  = [c["name"] for c in card_rewards]

    def _description_line(description: str | None) -> str:
        return f"\n📖 _{description}_" if description else ""

    total_new = len(titles) + len(cards)
    try:
        t_locale = get_locale(author.language_code)
        # Один титул
        if len(titles) == 1 and len(cards) == 0:
            await context.bot.send_message(
                chat_id=author_tg_id,
                text=t_locale.REWARD_SINGLE_TITLE.format(
                    title_name=titles[0],
                    description_line=_description_line(title_rewards[0].get("description")),
                ),
                parse_mode="Markdown",
            )
        # Одна карточка
        elif len(cards) == 1 and len(titles) == 0:
            # отправляем фото карточки если есть file_id
            file_id = card_rewards[0].get("file_id")
            caption = t_locale.REWARD_SINGLE_CARD.format(
                card_name=cards[0],
                description_line=_description_line(card_rewards[0].get("description")),
            )
            if file_id:
                await context.bot.send_photo(
                    chat_id=author_tg_id,
                    photo=file_id,
                    caption=caption,
                    parse_mode="Markdown",
                )
            else:
                await context.bot.send_message(
                    chat_id=author_tg_id,
                    text=caption,
                    parse_mode="Markdown",
                )
        # Несколько наград — единое сообщение
        elif total_new > 0:
            items = []
            for tr in title_rewards:
                line = f"🏆 {tr['name']}"
                if tr.get("description"):
                    line += f" — _{tr['description']}_"
                items.append(line)
            for cr in card_rewards:
                line = f"🛡 {cr['name']}"
                if cr.get("description"):
                    line += f" — _{cr['description']}_"
                items.append(line)
            items_text = "\n".join(items)
            await context.bot.send_message(
                chat_id=author_tg_id,
                text=t_locale.REWARD_MULTIPLE.format(items=items_text),
                parse_mode="Markdown",
            )
    except Exception:
        # Раньше ошибка тут тонула бесследно (даже банальная опечатка в
        # плейсхолдере локали навсегда осталась бы незамеченной).
        # Теперь она хотя бы попадает в логи.
        logger.exception(
            "Не удалось отправить уведомление о наградах пользователю %s (квест %s)",
            author_tg_id, quest_id,
        )

    # Анонс в группу о полученных титулах
    for title_info in rewards.get("titles", []):
        try:
            await context.bot.send_message(
                chat_id=guild_chat,
                text=author_t.TITLE_GRANTED_GROUP.format(
                    hero_name=author_name, title_name=title_info['name']),
                parse_mode="Markdown",
            )
        except Exception:
            logger.exception(
                "Не удалось анонсировать титул '%s' в группу гильдии (chat=%s)",
                title_info.get('name'), guild_chat,
            )

    # Лидерборд — топ-3 карточки
    for lb in lb_rewards:
        lb_t = get_locale(lb.get("language_code", "en"))
        await context.bot.send_photo(
            chat_id=lb["telegram_user_id"],
            photo=lb["file_id"],
            caption=lb_t.GM_TOP3_CARD_CAPTION.format(card_name=lb['name']),
            parse_mode="Markdown",
        )


# ── Поддержка при провале ────────────────────────────────────

async def handle_support_cheer(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query  = update.callback_query
    parts  = query.data.split(":")
    quest_id  = int(parts[1])
    activated = int(parts[2])

    db0 = get_session()
    try:
        voter0 = user_service.get_user_by_telegram_id(db0, query.from_user.id)
        t = get_locale(voter0.language_code if voter0 else "en")
    finally:
        db0.close()

    if activated == 1:
        await query.answer(t.SUPPORT_ALREADY_SENT)
        return

    await query.answer(t.SUPPORT_SENT)

    db = get_session()
    try:
        voter = user_service.get_user_by_telegram_id(db, query.from_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        if not quest:
            return
        guild      = guild_service.get_guild_by_id(db, quest.guild_id)
        chat_id    = guild.telegram_chat_id
        guild_id   = guild.id
        voter_name = voter.hero_name if voter else t.MEMBER_FALLBACK
    finally:
        db.close()

    used_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton(
            t.SUPPORTED_BY_BTN.format(voter_name=voter_name),
            callback_data=f"support_cheer:{quest_id}:1")
    ]])
    try:
        await query.edit_message_reply_markup(reply_markup=used_kb)
    except Exception:
        pass

    await send_guild_gif(context.bot, chat_id, "support", guild_id)


async def menu_new_quest_callback(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    return await new_quest_start(update, context)


# ── ConversationHandlers ─────────────────────────────────────

def build_quest_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex(menu_regex("MENU_NEW_QUEST")), new_quest_start),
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
                MessageHandler(filters.TEXT & ~filters.COMMAND, got_deadline_custom),
            ],
            AWAIT_PROOF: [
                MessageHandler(
                    filters.TEXT | filters.PHOTO | filters.VIDEO | filters.Document.ALL,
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
                    filters.TEXT | filters.PHOTO | filters.VIDEO | filters.Document.ALL,
                    got_proof)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_command)],
        per_message=False,
    )
