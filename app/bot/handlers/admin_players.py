"""Админ: список игроков, поиск, сообщение игроку, Premium."""
from __future__ import annotations

import re

from sqlalchemy import func, or_, select
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import Forbidden
from telegram.ext import ApplicationHandlerStop, ContextTypes

from app.bot.locales import menu_regex
from app.config import ADMIN_USER_IDS
from app.db.models.user import User
from app.db.session import session_scope
from app.services import guild_service, rewards_service, user_service

PAGE = 8
KEY = "adm_players_wait"  # ("search", None) | ("msg", telegram_id)
_MENU_KEYS = ("MENU_MY_QUESTS", "MENU_COMMITMENTS", "MENU_GUILD", "MENU_PROFILE",
              "MENU_SUPPORT", "MENU_HELP", "MENU_LEADERBOARD")


def _list_view(page: int, search: str | None = None):
    with session_scope() as db:
        stmt = select(User)
        if search:
            conds = [func.lower(User.hero_name).contains(search.lower(), autoescape=True)]
            if search.isdigit() and len(search) < 19:
                conds.append(User.telegram_user_id == int(search))
            stmt = stmt.where(or_(*conds))
        total = db.scalar(select(func.count()).select_from(stmt.subquery()))
        users = list(db.scalars(stmt.order_by(User.created_at.desc(), User.id.desc()).offset(page * PAGE).limit(PAGE)))
        rows = [[InlineKeyboardButton(
            f"{'👑 ' if user_service.is_personal_premium_active(u) else ''}{u.hero_name} · ур.{u.level} · ✅{u.quests_done}",
            callback_data=f"adm_p:card:{u.id}")] for u in users]
    nav = []
    if not search and page > 0:
        nav.append(InlineKeyboardButton("◀", callback_data=f"adm_p:list:{page - 1}"))
    if not search and (page + 1) * PAGE < total:
        nav.append(InlineKeyboardButton("▶", callback_data=f"adm_p:list:{page + 1}"))
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton("🔎 Поиск", callback_data="adm_p:search:0"),
                 InlineKeyboardButton("📋 Все", callback_data="adm_p:list:0")])
    head = f"🔎 «{search}»: найдено {total}" if search else f"👥 Игроков: {total} · стр. {page + 1}"
    if search and total > PAGE:
        head += f" (показаны первые {PAGE}, уточни запрос)"
    return head, InlineKeyboardMarkup(rows)


async def players_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id not in ADMIN_USER_IDS:
        return
    search = " ".join(context.args) if context.args else None
    text, kb = _list_view(0, search)
    await update.effective_message.reply_text(text, reply_markup=kb)


async def players_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.from_user.id not in ADMIN_USER_IDS:
        return
    _, action, raw = query.data.split(":")
    arg = int(raw)
    context.user_data.pop(KEY, None)

    if action == "list":
        text, kb = _list_view(arg)
        await query.message.reply_text(text, reply_markup=kb)
        return
    if action == "search":
        context.user_data[KEY] = ("search", None)
        await query.message.reply_text("🔎 Напиши имя героя (или часть) либо Telegram ID. Отмена: /cancel")
        return

    with session_scope() as db:
        user = user_service.get_user_by_id(db, arg)
        if not user:
            return
        if action == "prem":
            user_service.grant_personal_premium(db, user)
            rewards_service.grant_premium_card(db, user.id)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id) if user.active_guild_id else None
        premium = (f"до {user.premium_until:%d.%m.%Y}" if user.premium_until else "да") \
            if user_service.is_personal_premium_active(user) else "нет"
        text = (f"👤 {user.hero_name}\n🆔 {user.telegram_user_id}\n🎯 {user.main_goal}\n"
                f"📅 Регистрация: {user.created_at:%d.%m.%Y}\n🏰 {guild.title if guild else 'соло / без гильдии'}\n"
                f"✅ {user.quests_done} · ❌ {user.quests_failed} · 🔥 {user.current_streak} · ❄️ {user.streak_freeze_available}\n"
                f"👑 Premium: {premium}")
        tg_id = user.telegram_user_id

    if action == "msg":
        context.user_data[KEY] = ("msg", tg_id)
        await query.message.reply_text("✉️ Пришли сообщение (текст, фото, видео, голосовое). Отмена: /cancel")
        return
    if action == "prem":
        try:
            await context.bot.send_message(tg_id, "👑 Тебе выдан Personal Premium!")
        except Exception:
            pass
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("✉️ Написать", callback_data=f"adm_p:msg:{arg}")],
        [InlineKeyboardButton("💎 Выдать Premium", callback_data=f"adm_p:prem:{arg}")],
        [InlineKeyboardButton("◀ К списку", callback_data="adm_p:list:0")],
    ])
    await query.message.reply_text(text, reply_markup=kb)


async def players_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Группа -1: перехватывает ввод админа только когда ждём поиск/сообщение."""
    pending = context.user_data.get(KEY) if context.user_data is not None else None
    if not pending or update.effective_user.id not in ADMIN_USER_IDS:
        return
    message = update.message
    if message is None:
        return
    text = message.text or ""
    if text.startswith("/cancel"):
        context.user_data.pop(KEY)
        await message.reply_text("Отменено.")
        raise ApplicationHandlerStop
    if text.startswith("/") or any(re.match(menu_regex(k), text) for k in _MENU_KEYS):
        context.user_data.pop(KEY)
        return  # команда или кнопка меню — не отправляем это игроку

    context.user_data.pop(KEY)
    mode, tg_id = pending
    if mode == "search":
        head, kb = _list_view(0, text.strip())
        await message.reply_text(head, reply_markup=kb)
    else:
        try:
            await context.bot.send_message(tg_id, "📨 Сообщение от Создателя:")
            await context.bot.copy_message(chat_id=tg_id, from_chat_id=message.chat_id, message_id=message.message_id)
            await message.reply_text("✅ Отправлено.")
        except Forbidden:
            await message.reply_text("❌ Игрок заблокировал бота.")
        except Exception as e:
            await message.reply_text(f"❌ Не отправлено: {e}")
    raise ApplicationHandlerStop
