"""
Квесты: создание, "мои квесты", отправка пруфа, голосование гильдии,
поддержка при провале.

Главное отличие от оригинала: `handle_vote` был на 150+ строк и содержал
внутри себя весь расчёт награды, обновление стрика, вызов автонаград,
обновление win_streak гильдии — вперемешку с отправкой сообщений в Telegram.
Вся эта бизнес-логика теперь в `quest_service.complete_quest_and_reward()` /
`.reject_quest()` / `.fail_quest_deadline()` — хендлер только вызывает один
метод и форматирует уведомления по результату.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes,
    ConversationHandler, MessageHandler, filters,
)

from app.bot.keyboards.quest import (
    build_vote_keyboard, format_deadline_label, localized_cancel_kb,
)
from app.bot.locales import get_locale
from app.bot.texts import tx
from app.bot.media import send_guild_gif
from app.db.session import session_scope
from app.domain import balance
from app.domain.enums import ProofType, QuestStatus
from app.services import guild_service, media_service, quest_service, user_service

logger = logging.getLogger(__name__)

Q_TITLE, Q_DESC, Q_DIFFICULTY, Q_DEADLINE = range(10, 14)
AWAIT_PROOF = 20

# Лимиты размера доказательств выполнения квеста (в байтах). file_id
# пересылается гильдии через Telegram-серверы напрямую, так что это не
# ограничение на скачивание ботом — просто разумный бизнес-лимит.
MAX_PROOF_PHOTO_BYTES = 10 * 1024 * 1024
MAX_PROOF_VIDEO_BYTES = 50 * 1024 * 1024
MAX_PROOF_DOCUMENT_BYTES = 20 * 1024 * 1024

DEADLINE_PRESETS = {
    "1h": timedelta(hours=1), "3h": timedelta(hours=3), "6h": timedelta(hours=6),
    "1d": timedelta(days=1), "2d": timedelta(days=2), "3d": timedelta(days=3),
    "7d": timedelta(days=7), "14d": timedelta(days=14),
}


async def cancel_quest_creation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    t = get_locale(context.user_data.get("lang", "en"))
    await query.edit_message_text(t.QUEST_CREATION_CANCELLED)
    context.user_data.clear()
    return ConversationHandler.END


async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    t = get_locale(context.user_data.get("lang", "en"))
    await update.message.reply_text(t.ACTION_CANCELLED)
    context.user_data.clear()
    return ConversationHandler.END


# ── Создание квеста ──────────────────────────────────────────

async def new_quest_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if query:
        await query.answer()

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            msg = query.message if query else update.message
            await msg.reply_text(get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return ConversationHandler.END
        lang = user.language_code

    t = get_locale(lang)
    context.user_data["lang"] = lang

    buttons = [[InlineKeyboardButton(tmpl, callback_data=f"tmpl:{tmpl}")] for tmpl in t.QUEST_TEMPLATES]
    buttons.append([InlineKeyboardButton(t.BTN_CANCEL, callback_data="quest_cancel")])
    target = query.message if query else update.message
    await target.reply_text(t.ASK_QUEST_TITLE, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons))
    return Q_TITLE


async def got_quest_template(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    t = get_locale(context.user_data.get("lang", "ru"))
    title = query.data.split(":", 1)[1]
    if title == t.QUEST_TEMPLATES[-1]:
        await query.edit_message_text(t.ASK_QUEST_TITLE_PLAIN, reply_markup=localized_cancel_kb(t))
        return Q_TITLE
    context.user_data["quest_title"] = title
    await query.edit_message_text(t.ASK_QUEST_DESC, parse_mode="Markdown", reply_markup=localized_cancel_kb(t))
    return Q_DESC


async def got_quest_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["quest_title"] = update.message.text.strip()
    t = get_locale(context.user_data.get("lang", "ru"))
    await update.message.reply_text(t.ASK_QUEST_DESC, parse_mode="Markdown", reply_markup=localized_cancel_kb(t))
    return Q_DESC


async def got_quest_desc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    context.user_data["quest_desc"] = None if text == "/skip" else text
    t = get_locale(context.user_data.get("lang", "ru"))
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.DIFF_EASY_BTN, callback_data="diff:easy"),
         InlineKeyboardButton(t.DIFF_MEDIUM_BTN, callback_data="diff:medium")],
        [InlineKeyboardButton(t.DIFF_HARD_BTN, callback_data="diff:hard")],
        [InlineKeyboardButton(t.BTN_CANCEL, callback_data="quest_cancel")],
    ])
    await update.message.reply_text(t.ASK_QUEST_DIFFICULTY, parse_mode="Markdown", reply_markup=keyboard)
    return Q_DIFFICULTY


async def got_difficulty(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    context.user_data["difficulty"] = query.data.split(":")[1]
    t = get_locale(context.user_data.get("lang", "ru"))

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
    await query.edit_message_text(t.ASK_QUEST_DEADLINE, parse_mode="Markdown", reply_markup=keyboard)
    context.user_data["deadline_base"] = datetime.utcnow()
    return Q_DEADLINE


async def got_deadline_preset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    preset = query.data.split(":")[1]
    t = get_locale(context.user_data.get("lang", "ru"))

    if preset == "custom":
        await query.edit_message_text(t.ASK_CUSTOM_DEADLINE, parse_mode="Markdown", reply_markup=localized_cancel_kb(t))
        context.user_data["awaiting_custom"] = True
        return Q_DEADLINE

    base = context.user_data.get("deadline_base", datetime.utcnow())
    deadline = base + DEADLINE_PRESETS.get(preset, timedelta(days=1))
    return await _save_quest(query.from_user.id, deadline, context, query=query)


async def got_deadline_custom(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not context.user_data.get("awaiting_custom"):
        return Q_DEADLINE

    t = get_locale(context.user_data.get("lang", "ru"))
    text = update.message.text.strip().lower()
    base = context.user_data.get("deadline_base", datetime.utcnow())

    delta = None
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
        await update.message.reply_text(t.DEADLINE_PARSE_ERROR, parse_mode="Markdown", reply_markup=localized_cancel_kb(t))
        return Q_DEADLINE
    if delta > timedelta(days=365):
        await update.message.reply_text(t.DEADLINE_TOO_LONG, reply_markup=localized_cancel_kb(t))
        return Q_DEADLINE

    context.user_data["awaiting_custom"] = False
    return await _save_quest(update.effective_user.id, base + delta, context, message=update.message)


async def _save_quest(user_id: int, deadline: datetime, context, query=None, message=None) -> int:
    lang = context.user_data.get("lang", "ru")
    t = get_locale(lang)

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, user_id)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id) if user.active_guild_id else None
        diff = context.user_data["difficulty"]
        deadline_str = format_deadline_label(deadline, t=t)

        quest = quest_service.create_quest(
            db=db, user_id=user.id, guild_id=guild.id if guild else None, title=context.user_data["quest_title"],
            difficulty=diff, deadline=deadline, description=context.user_data.get("quest_desc"),
        )
        if guild:
            guild_service.log_event(db, guild.id, "new_quest", user_id=user.id, quest_id=quest.id)

        guild_chat_id, display_name = guild.telegram_chat_id if guild else None, user_service.get_display_name(user)
        quest_title, reward_points, xp_reward = quest.title, quest.reward_points, quest.xp_reward

    if guild_chat_id:
        try:
            await context.bot.send_message(
                chat_id=guild_chat_id,
                text=t.GROUP_NEW_QUEST.format(
                    hero_name=display_name, quest_title=quest_title, difficulty=t.DIFFICULTY_LABELS[diff],
                    points=reward_points, xp=xp_reward, deadline=deadline_str,
                ),
                parse_mode="Markdown",
            )
        except Exception:
            logger.warning("Не удалось объявить квест в гильдии %s", guild_chat_id)
    text_out = t.QUEST_CREATED.format(
        quest_title=quest_title, difficulty=t.DIFFICULTY_LABELS[diff],
        points=reward_points, xp=xp_reward, deadline=deadline_str,
    )

    if query:
        await query.edit_message_text(text_out, parse_mode="Markdown")
    elif message:
        await message.reply_text(text_out, parse_mode="Markdown")
    return ConversationHandler.END


# ── Мои квесты ───────────────────────────────────────────────

async def my_quests(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        quests = quest_service.get_active_quests(db, user.id)

        if not quests:
            keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(t.CREATE_QUEST_BTN, callback_data="menu:new_quest")]])
            await update.message.reply_text(t.NO_ACTIVE_QUESTS, parse_mode="Markdown", reply_markup=keyboard)
            return

        now = datetime.utcnow()
        text = t.MY_QUESTS_HEADER
        buttons = [[InlineKeyboardButton(t.CREATE_QUEST_BTN, callback_data="menu:new_quest")]]
        for q in quests:
            icon = "📋" if q.status == QuestStatus.PENDING_REVIEW.value else "⚔️"
            delta = q.deadline - now
            if delta.total_seconds() > 0:
                hours = int(delta.total_seconds() / 3600)
                time_left = t.TIME_LEFT_HOURS.format(hours=hours) if hours < 24 else t.TIME_LEFT_DAYS.format(days=delta.days)
            else:
                time_left = t.TIME_OVERDUE
            text += (
                f"{icon} *{q.title}*\n  {t.DIFFICULTY_LABELS[q.difficulty]} | "
                + t.QUEST_REP_XP_LINE.format(points=q.reward_points, xp=q.xp_reward, time_left=time_left)
            )
            if q.status != QuestStatus.PENDING_REVIEW.value:
                short_title = q.title if len(q.title) <= 28 else q.title[:27] + "…"
                buttons.append([InlineKeyboardButton(t.FINISH_EARLY_BTN.format(title=short_title), callback_data=f"quest_done:{q.id}")])

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons))


# ── Результат квеста (досрочно) ──────────────────────────────

async def quest_result_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    action, quest_id_str = query.data.split(":")
    quest_id = int(quest_id_str)
    context.user_data["pending_quest_id"] = quest_id

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        lang = user.language_code if user else "ru"
        t = get_locale(lang)
        quest = quest_service.get_quest_by_id(db, quest_id)
        is_open = bool(user and quest and quest.user_id == user.id and quest.status == QuestStatus.ACTIVE.value)
    if not is_open:
        await query.message.reply_text(tx(lang, "QUEST_CLOSED"))
        return ConversationHandler.END

    if action == "quest_done":
        await query.edit_message_text(t.ASK_PROOF, parse_mode="Markdown")
        return AWAIT_PROOF

    # Провал по собственной инициативе
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        guild = guild_service.get_guild_by_id(db, quest.guild_id) if quest.guild_id else None
        t = get_locale(user.language_code)

        quest_service.fail_quest_deadline(db, quest, user, guild)
        chat_id = guild.telegram_chat_id if guild else None
        guild_id_out, hero_name, quest_title = quest.guild_id, user.hero_name, quest.title

    if chat_id:
        support_kb = InlineKeyboardMarkup([[InlineKeyboardButton(t.SUPPORT_BTN, callback_data=f"support_cheer:{quest_id}:0")]])
        try:
            await context.bot.send_message(
                chat_id=chat_id, text=t.GROUP_QUEST_FAILED.format(hero_name=hero_name, quest_title=quest_title),
                parse_mode="Markdown", reply_markup=support_kb,
            )
            with session_scope() as db3:
                await send_guild_gif(context.bot, chat_id, "fail", db3, guild_id_out)
        except Exception:
            logger.warning("Не удалось сообщить о провале в гильдию %s", chat_id)
    await query.edit_message_text(t.QUEST_FAILED_PRIVATE, parse_mode="Markdown")
    return ConversationHandler.END


# ── Доказательство ───────────────────────────────────────────

async def got_proof(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    quest_id = context.user_data.get("pending_quest_id")
    if not quest_id:
        await update.message.reply_text(get_locale("en").ERROR_GENERIC)
        return ConversationHandler.END

    with session_scope() as db:
        lang_user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t_early = get_locale(lang_user.language_code if lang_user else "ru")

    msg_in = update.message
    doc = msg_in.document
    if msg_in.photo:
        proof_type, proof_obj = ProofType.PHOTO.value, msg_in.photo[-1]
        size_limit, kind_label = MAX_PROOF_PHOTO_BYTES, t_early.PROOF_KIND_PHOTO
    elif msg_in.video:
        proof_type, proof_obj = ProofType.VIDEO.value, msg_in.video
        size_limit, kind_label = MAX_PROOF_VIDEO_BYTES, t_early.PROOF_KIND_VIDEO
    elif doc and (doc.mime_type or "").startswith(("image/", "video/", "application/pdf")):
        proof_type, proof_obj = ProofType.DOCUMENT.value, doc
        size_limit, kind_label = MAX_PROOF_DOCUMENT_BYTES, t_early.PROOF_KIND_DOCUMENT
    else:
        await msg_in.reply_text(tx(t_early.__name__.rsplit(".", 1)[-1], "NEED_MEDIA"))
        return AWAIT_PROOF
    proof_content = proof_obj.file_id

    if proof_obj is not None and getattr(proof_obj, "file_size", None) and size_limit and proof_obj.file_size > size_limit:
        await update.message.reply_text(
            t_early.PROOF_TOO_LARGE.format(limit_mb=size_limit // (1024 * 1024), kind=kind_label), parse_mode="Markdown",
        )
        return AWAIT_PROOF

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        lang = user.language_code
        t = get_locale(lang)
        if not quest or quest.user_id != user.id or quest.status != QuestStatus.ACTIVE.value:
            await update.message.reply_text(tx(lang, "QUEST_CLOSED"))
            return ConversationHandler.END

        guild = guild_service.get_guild_by_id(db, quest.guild_id) if quest.guild_id else None
        quest_service.submit_for_review(db, quest, proof_type, proof_content)

        # Соло или в гильдии некому набрать нужные голоса — проверяет админ.
        to_admin = guild is None
        if guild:
            votes_needed = quest_service.get_votes_needed(db, guild.id, quest.difficulty)
            to_admin = guild_service.get_member_count(db, guild.id) - 1 < votes_needed
            guild_service.log_event(db, guild.id, "quest_pending", user_id=user.id, quest_id=quest.id)

        if not to_admin:
            chat_id, hero_name_out = guild.telegram_chat_id, user.hero_name
            pending_text = (
                t.GROUP_QUEST_PENDING_REVIEW.format(hero_name=user_service.get_display_name(user), quest_title=quest.title)
                + t.NEED_VOTES_LINE.format(votes_needed=votes_needed)
            )
            msg = await context.bot.send_message(
                chat_id=chat_id, text=pending_text, parse_mode="Markdown",
                reply_markup=build_vote_keyboard(quest.id, 0, 0, votes_needed),
            )
            caption = t.PROOF_FROM.format(hero_name=hero_name_out)
            if proof_type == ProofType.PHOTO.value:
                await context.bot.send_photo(chat_id=chat_id, photo=proof_content, caption=caption)
            elif proof_type == ProofType.VIDEO.value:
                await context.bot.send_video(chat_id=chat_id, video=proof_content, caption=caption)
            else:
                await context.bot.send_document(chat_id=chat_id, document=proof_content, caption=caption)
            quest_service.set_vote_message_id(db, quest, msg.message_id)

    if to_admin:
        from app.bot.handlers.review import send_to_admins
        await send_to_admins(context.bot, quest_id)
        await update.message.reply_text(tx(lang, "SENT_TO_CREATOR"))
    else:
        await update.message.reply_text(t.QUEST_SENT_FOR_REVIEW, parse_mode="Markdown")
    return ConversationHandler.END


# ── Голосование ──────────────────────────────────────────────

async def handle_vote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    action, quest_id_str = query.data.split(":")
    quest_id = int(quest_id_str)
    vote = action == "vote_yes"

    with session_scope() as db:
        voter = user_service.get_user_by_telegram_id(db, query.from_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        t = get_locale(voter.language_code if voter else "ru")

        if not voter or not quest:
            await query.answer(t.ERROR_GENERIC, show_alert=True)
            return
        if quest.status != QuestStatus.PENDING_REVIEW.value:
            # НАЙДЕННЫЙ БАГ: без этой проверки повторный/протухший клик по
            # кнопке голосования на уже завершённом квесте (COMPLETED/FAILED)
            # добавлял ЕЩЁ один голос — и если yes_votes всё ещё оставался
            # >= votes_needed (а он не может уменьшиться), quest_service.
            # complete_quest_and_reward вызывался ПОВТОРНО, задваивая XP/
            # репутацию/карточки автору. Теперь голосование в принципе
            # невозможно, если квест уже не ждёт голосов.
            await query.answer(t.VOTE_ALREADY, show_alert=True)
            return
        if voter.id == quest.user_id:
            await query.answer(t.VOTE_OWN_QUEST, show_alert=True)
            return
        if quest_service.add_vote(db, quest_id, voter.id, vote) is None:
            await query.answer(t.VOTE_ALREADY, show_alert=True)
            return

        if vote:
            # Небольшая репутация за подтверждающий голос — только "да", не
            # "нет" (иначе поощряли бы токсичное отклонение чужих квестов).
            # См. обсуждение в чате: репутация теперь больше отражает
            # социальную/групповую активность, а не только личный объём.
            # add_reputation_only (не add_reputation_and_xp!) — голосующий не
            # выполнял квест, инкремент quests_done тут был бы багом.
            user_service.add_reputation_only(db, voter, balance.VOTE_REPUTATION_REWARD)

        await query.answer(t.VOTE_REGISTERED)

        guild = guild_service.get_guild_by_id(db, quest.guild_id)
        votes_needed = quest_service.get_votes_needed(db, guild.id, quest.difficulty)
        yes_votes, no_votes = quest_service.count_votes(db, quest_id)

        new_kb = build_vote_keyboard(quest_id, yes_votes, no_votes, votes_needed)
        if quest.vote_message_id:
            try:
                await context.bot.edit_message_reply_markup(
                    chat_id=guild.telegram_chat_id, message_id=quest.vote_message_id, reply_markup=new_kb,
                )
            except Exception:
                pass  # сообщение могло быть удалено — не критично

        author = user_service.get_user_by_id(db, quest.user_id)
        author_t = get_locale(author.language_code)
        outcome = None

        if yes_votes >= votes_needed:
            result = quest_service.complete_quest_and_reward(db, quest, author, guild)
            outcome = "completed"
            notif = dict(
                guild_chat=guild.telegram_chat_id, guild_id=guild.id, author_tg_id=author.telegram_user_id,
                author_name=user_service.get_display_name(author), quest_title=quest.title,
                rep_pts=result.reputation_gained, xp_pts=result.xp_gained, streak=result.new_streak,
                level=author.level, level_name=author_t.get_level_name(author.level),
                new_win_streak=result.new_win_streak, new_titles=result.new_titles,
                new_cards=result.new_cards, leaderboard_rewards=result.leaderboard_rewards,
                referrer_new_titles=result.referrer_new_titles, referrer_telegram_id=result.referrer_telegram_id,
                referrer_language_code=result.referrer_language_code,
            )
        elif no_votes >= votes_needed:
            quest_service.reject_quest(db, quest, author, guild)
            outcome = "rejected"
            notif = dict(
                guild_chat=guild.telegram_chat_id, guild_id=guild.id, author_tg_id=author.telegram_user_id,
                author_name=user_service.get_display_name(author), quest_title=quest.title,
            )
        else:
            return

    if outcome == "rejected":
        # БАГ-ФИКС: раньше отклонённый голосованием квест не получал ни
        # fail-гифку, ни кнопку поддержки — в отличие от провала по дедлайну/
        # самоотметке. С точки зрения пользователя это тот же провал, и
        # реакция должна быть той же самой (см. диалог с пользователем).
        support_kb = InlineKeyboardMarkup([[InlineKeyboardButton(author_t.SUPPORT_BTN, callback_data=f"support_cheer:{quest_id}:0")]])
        await context.bot.send_message(
            chat_id=notif["guild_chat"],
            text=author_t.GROUP_QUEST_REJECTED.format(hero_name=notif["author_name"], quest_title=notif["quest_title"]),
            parse_mode="Markdown", reply_markup=support_kb,
        )
        with session_scope() as db2:
            await send_guild_gif(context.bot, notif["guild_chat"], "fail", db2, notif["guild_id"])
        await context.bot.send_message(chat_id=notif["author_tg_id"], text=author_t.QUEST_REJECTED_PRIVATE, parse_mode="Markdown")
        return

    await _notify_quest_completed(context, author_t, notif)


async def _notify_quest_completed(context: ContextTypes.DEFAULT_TYPE, author_t, n: dict) -> None:
    if n["guild_chat"]:
        await context.bot.send_message(
        chat_id=n["guild_chat"],
        text=author_t.GROUP_QUEST_COMPLETED.format(
            hero_name=n["author_name"], quest_title=n["quest_title"], points=n["rep_pts"], xp=n["xp_pts"],
            streak=n["streak"], level=n["level"], level_name=n["level_name"],
        ),
        parse_mode="Markdown",
    )

    # GIF — праздничная каждые 5 побед подряд
    with session_scope() as db:
        if not n["guild_chat"]:
            pass
        elif n["new_win_streak"] % 5 == 0:
            celebration_gif = media_service.get_random_guild_gif(db, n["guild_id"], "celebration")
            if celebration_gif:
                await context.bot.send_animation(
                    chat_id=n["guild_chat"], animation=celebration_gif,
                    caption=author_t.STREAK_CELEBRATION.format(streak=n["new_win_streak"]), parse_mode="Markdown",
                )
            else:
                await send_guild_gif(context.bot, n["guild_chat"], "success", db, n["guild_id"])
        else:
            await send_guild_gif(context.bot, n["guild_chat"], "success", db, n["guild_id"])

    await context.bot.send_message(
        chat_id=n["author_tg_id"],
        text=author_t.QUEST_COMPLETED_PRIVATE.format(
            hero_name=n["author_name"], quest_title=n["quest_title"], points=n["rep_pts"], xp=n["xp_pts"],
            streak=n["streak"], level=n["level"], level_name=n["level_name"],
        ),
        parse_mode="Markdown",
    )

    await _notify_new_rewards(context, author_t, n["author_tg_id"], n["new_titles"], n["new_cards"])

    for title_info in (n["new_titles"] if n["guild_chat"] else []):
        try:
            await context.bot.send_message(
                chat_id=n["guild_chat"],
                text=author_t.TITLE_GRANTED_GROUP.format(hero_name=n["author_name"], title_name=title_info["name"]),
                parse_mode="Markdown",
            )
        except Exception:
            logger.exception("Не удалось анонсировать титул '%s' в группу гильдии (chat=%s)", title_info.get("name"), n["guild_chat"])

    for lb in n["leaderboard_rewards"]:
        lb_t = get_locale(lb.get("language_code", "en"))
        await context.bot.send_photo(
            chat_id=lb["telegram_user_id"], photo=lb["file_id"],
            caption=lb_t.GM_TOP3_CARD_CAPTION.format(card_name=lb["name"]), parse_mode="Markdown",
        )

    # Рефералка: реферер мог получить новый титул за то, что ЭТОТ автор
    # (которого он пригласил) только что выполнил свой первый квест — см.
    # quest_service.py::complete_quest_and_reward. Уведомляем отдельным DM,
    # т.к. реферер — не обязательно тот же человек и не обязательно онлайн
    # в этом диалоге.
    if n.get("referrer_new_titles") and n.get("referrer_telegram_id"):
        ref_t = get_locale(n.get("referrer_language_code") or "en")
        for title_info in n["referrer_new_titles"]:
            try:
                await context.bot.send_message(
                    chat_id=n["referrer_telegram_id"],
                    text=ref_t.REFERRAL_TITLE_GRANTED_MSG.format(title_name=title_info["name"]),
                    parse_mode="Markdown",
                )
            except Exception:
                logger.exception("Не удалось уведомить реферера %s о новом титуле", n["referrer_telegram_id"])


def _description_line(description: str | None) -> str:
    return f"\n📖 _{description}_" if description else ""


async def _notify_new_rewards(context: ContextTypes.DEFAULT_TYPE, t_locale, author_tg_id: int, title_rewards: list, card_rewards: list) -> None:
    titles = [x["name"] for x in title_rewards]
    cards = [x["name"] for x in card_rewards]
    total_new = len(titles) + len(cards)

    try:
        if len(titles) == 1 and len(cards) == 0:
            await context.bot.send_message(
                chat_id=author_tg_id,
                text=t_locale.REWARD_SINGLE_TITLE.format(title_name=titles[0], description_line=_description_line(title_rewards[0].get("description"))),
                parse_mode="Markdown",
            )
        elif len(cards) == 1 and len(titles) == 0:
            file_id = card_rewards[0].get("file_id")
            caption = t_locale.REWARD_SINGLE_CARD.format(card_name=cards[0], description_line=_description_line(card_rewards[0].get("description")))
            if file_id:
                await context.bot.send_photo(chat_id=author_tg_id, photo=file_id, caption=caption, parse_mode="Markdown")
            else:
                await context.bot.send_message(chat_id=author_tg_id, text=caption, parse_mode="Markdown")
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
            await context.bot.send_message(
                chat_id=author_tg_id, text=t_locale.REWARD_MULTIPLE.format(items="\n".join(items)), parse_mode="Markdown",
            )
    except Exception:
        logger.exception("Не удалось отправить уведомление о наградах пользователю %s", author_tg_id)


# ── Поддержка при провале ────────────────────────────────────

async def handle_support_cheer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    parts = query.data.split(":")
    quest_id, activated = int(parts[1]), int(parts[2])

    with session_scope() as db:
        voter0 = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(voter0.language_code if voter0 else "en")

    if activated == 1:
        await query.answer(t.SUPPORT_ALREADY_SENT)
        return
    await query.answer(t.SUPPORT_SENT)

    with session_scope() as db:
        voter = user_service.get_user_by_telegram_id(db, query.from_user.id)
        quest = quest_service.get_quest_by_id(db, quest_id)
        if not quest:
            return
        guild = guild_service.get_guild_by_id(db, quest.guild_id)
        chat_id, guild_id_out = guild.telegram_chat_id, guild.id
        voter_name = voter.hero_name if voter else t.MEMBER_FALLBACK

    used_kb = InlineKeyboardMarkup([[InlineKeyboardButton(t.SUPPORTED_BY_BTN.format(voter_name=voter_name), callback_data=f"support_cheer:{quest_id}:1")]])
    try:
        await query.edit_message_reply_markup(reply_markup=used_kb)
    except Exception:
        pass

    with session_scope() as db2:
        await send_guild_gif(context.bot, chat_id, "support", db2, guild_id_out)


# ── ConversationHandlers ─────────────────────────────────────

def build_quest_handler() -> ConversationHandler:
    return ConversationHandler(
        # БАГ-ФИКС: раньше "menu:new_quest" обрабатывался отдельным
        # CallbackQueryHandler'ом ВНЕ этого ConversationHandler — значит
        # последующие сообщения (название/сложность/дедлайн квеста) не
        # попадали под отслеживаемое состояние диалога. Теперь это прямая
        # точка входа conversation'а.
        entry_points=[CallbackQueryHandler(new_quest_start, pattern=r"^menu:new_quest$")],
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
            AWAIT_PROOF: [MessageHandler((filters.TEXT & ~filters.COMMAND) | filters.PHOTO | filters.VIDEO | filters.Document.ALL, got_proof)],
        },
        fallbacks=[CommandHandler("cancel", cancel_command)],
        per_message=False,
    )


def build_quest_result_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(quest_result_callback, pattern=r"^quest_(done|fail):\d+$")],
        allow_reentry=True,
        states={
            AWAIT_PROOF: [MessageHandler((filters.TEXT & ~filters.COMMAND) | filters.PHOTO | filters.VIDEO | filters.Document.ALL, got_proof)],
        },
        fallbacks=[CommandHandler("cancel", cancel_command)],
        per_message=False,
    )
