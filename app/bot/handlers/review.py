"""Проверка заданий админом: соло-игроки и гильдии, где некому голосовать."""
from __future__ import annotations

import logging

from sqlalchemy import select
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from app.bot.locales import get_locale
from app.config import ADMIN_USER_IDS
from app.db.models.quest import Quest
from app.db.session import session_scope
from app.domain.enums import ProofType, QuestStatus
from app.services import guild_service, quest_service, user_service

logger = logging.getLogger(__name__)


async def send_to_admins(bot, quest_id: int, only: int | None = None) -> None:
    with session_scope() as db:
        quest = quest_service.get_quest_by_id(db, quest_id)
        user = user_service.get_user_by_id(db, quest.user_id)
        caption = (f"👁 Проверка задания #{quest.id}\n👤 {user.hero_name} (ID {user.telegram_user_id})\n"
                   f"📜 {quest.title}\n{quest.description or ''}")[:1000]
        kind, content = quest.proof_type, quest.proof_content

    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Принять", callback_data=f"adm_q:ok:{quest_id}"),
        InlineKeyboardButton("❌ Отклонить", callback_data=f"adm_q:no:{quest_id}"),
    ]])
    for admin_id in ([only] if only else ADMIN_USER_IDS):
        try:
            if kind == ProofType.PHOTO.value:
                await bot.send_photo(admin_id, content, caption=caption, reply_markup=kb)
            elif kind == ProofType.VIDEO.value:
                await bot.send_video(admin_id, content, caption=caption, reply_markup=kb)
            elif kind == ProofType.DOCUMENT.value:
                await bot.send_document(admin_id, content, caption=caption, reply_markup=kb)
            else:  # старые текстовые пруфы, отправленные до обновления
                await bot.send_message(admin_id, f"{caption}\n\n📝 {content}"[:4000], reply_markup=kb)
        except Exception:
            logger.exception("Не удалось отправить задание %s админу %s", quest_id, admin_id)


async def send_pending_queue(bot, admin_id: int) -> None:
    """Всё, что ждёт проверки и где некому голосовать (в т.ч. зависшее до обновления)."""
    with session_scope() as db:
        ids = []
        for quest in db.scalars(select(Quest).where(Quest.status == QuestStatus.PENDING_REVIEW.value).order_by(Quest.id)):
            if quest.guild_id is None or (
                guild_service.get_member_count(db, quest.guild_id) - 1
                < quest_service.get_votes_needed(db, quest.guild_id, quest.difficulty)
            ):
                ids.append(quest.id)
    if not ids:
        await bot.send_message(admin_id, "📭 Заданий на проверку нет.")
        return
    await bot.send_message(admin_id, f"📥 В очереди: {len(ids)}. Показываю первые {min(len(ids), 10)}.")
    for quest_id in ids[:10]:
        await send_to_admins(bot, quest_id, only=admin_id)


async def review_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query.from_user.id not in ADMIN_USER_IDS:
        await query.answer()
        return
    _, verdict, raw_id = query.data.split(":")
    quest_id = int(raw_id)

    with session_scope() as db:
        quest = quest_service.get_quest_by_id(db, quest_id)
        if not quest or quest.status != QuestStatus.PENDING_REVIEW.value:
            await query.answer("Уже проверено.", show_alert=True)
            return
        author = user_service.get_user_by_id(db, quest.user_id)
        guild = guild_service.get_guild_by_id(db, quest.guild_id) if quest.guild_id else None
        author_t = get_locale(author.language_code)
        notif = dict(
            guild_chat=guild.telegram_chat_id if guild else None, guild_id=quest.guild_id,
            author_tg_id=author.telegram_user_id,
            author_name=user_service.get_display_name(author), quest_title=quest.title,
        )
        if verdict == "ok":
            r = quest_service.complete_quest_and_reward(db, quest, author, guild)
            notif.update(
                rep_pts=r.reputation_gained, xp_pts=r.xp_gained, streak=r.new_streak,
                level=author.level, level_name=author_t.get_level_name(author.level),
                new_win_streak=r.new_win_streak, new_titles=r.new_titles, new_cards=r.new_cards,
                leaderboard_rewards=r.leaderboard_rewards, referrer_new_titles=r.referrer_new_titles,
                referrer_telegram_id=r.referrer_telegram_id, referrer_language_code=r.referrer_language_code,
            )
        else:
            quest_service.reject_quest(db, quest, author, guild)

    await query.answer("✅ Принято" if verdict == "ok" else "❌ Отклонено")
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        pass
    try:
        if verdict == "ok":
            from app.bot.handlers.quest import _notify_quest_completed
            await _notify_quest_completed(context, author_t, notif)
        else:
            await context.bot.send_message(notif["author_tg_id"], author_t.QUEST_REJECTED_PRIVATE, parse_mode="Markdown")
    except Exception:
        logger.exception("Не удалось уведомить о результате проверки квеста %s", quest_id)
