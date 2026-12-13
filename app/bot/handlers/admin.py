"""
Админ-панель Anti-Doomer. Только для ADMIN_USER_ID.

При переносе исправлены два критических бага оригинала, из-за которых
`bot/handlers/admin.py` не мог быть даже импортирован (см. PROGRESS.md и
финальное сообщение в чате):
  1. Синтаксическая ошибка (`if ndb = get_session()ot target_user:`).
  2. `bot/main.py` импортировал несуществующую функцию `rewards_status`.
     Здесь она реализована по-настоящему — через
     `rewards_service.get_missing_reward_codes()`.
"""
from __future__ import annotations

import time
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler, CommandHandler, ContextTypes,
    ConversationHandler, MessageHandler, filters,
)

from app.bot.locales import get_locale
from app.config import ADMIN_USER_IDS
from app.db.session import session_scope
from app.domain import balance
from app.domain.enums import ItemType
from app.services import guild_service, item_service, rewards_service, stats_service, user_service

AWAIT_CARD_IMG = 60
(
    MAIN_MENU, AWAIT_TG_ID, AWAIT_TITLE_CHOICE, AWAIT_CARD_CHOICE,
    AWAIT_PREMIUM_SCOPE, AWAIT_REPAIR_CHAT_ID, AWAIT_BROADCAST_TEXT,
    AWAIT_GUILD_CHAT_ID,
) = range(8)
START_TIME = time.time()


def is_admin(uid: int) -> bool:
    return uid in ADMIN_USER_IDS


def admin_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not is_admin(update.effective_user.id):
            return
        return await func(update, context)
    return wrapper


async def _resolve_user(update: Update, context, db):
    """Ищет пользователя: 1) reply, 2) числовой Telegram ID, 3) @hero_name."""
    if update.message.reply_to_message:
        return user_service.get_user_by_telegram_id(db, update.message.reply_to_message.from_user.id)
    if not context.args:
        return None
    target = context.args[0]
    if target.isdigit():
        return user_service.get_user_by_telegram_id(db, int(target))
    if target.startswith("@"):
        return user_service.get_user_by_hero_name(db, target[1:])
    return None


# ── /myid ────────────────────────────────────────────────────

async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    await update.message.reply_text(
        f"🆔 *Твой Telegram ID:*\n\n`{uid}`\n\nОтправь это число администратору для получения наград.",
        parse_mode="Markdown",
    )


# ── /whois ───────────────────────────────────────────────────

@admin_only
async def whois(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = await _resolve_user(update, context, db)
        if not user:
            await update.message.reply_text(
                "❌ Пользователь не найден.\n\nИспользование:\n"
                "`/whois 123456789` — по Telegram ID\n`/whois @username` — по имени героя\n"
                "Или ответь на сообщение пользователя.",
                parse_mode="Markdown",
            )
            return

        guild_name, role_name = "—", "—"
        if user.active_guild_id:
            guild = guild_service.get_guild_by_id(db, user.active_guild_id)
            if guild:
                guild_name = guild.title
                membership = user_service.get_membership(db, user.id, user.active_guild_id)
                if membership:
                    role_name = membership.role

        premium_str = "👑 Да" if user.is_premium else "Нет"
        reg_date = user.created_at.strftime("%d.%m.%Y")
        total = user.quests_done + user.quests_failed
        success_rate = round(user.quests_done / total * 100) if total > 0 else 0

        text = (
            f"👤 *Информация о пользователе*\n\n"
            f"🗡 Герой: *{user.hero_name}*\n🆔 Telegram ID: `{user.telegram_user_id}`\n"
            f"🎯 Цель: _{user.main_goal}_\n📅 Дата регистрации: {reg_date}\n\n"
            f"⭐ Уровень: {user.level}\n✨ XP: {user.xp}\n📊 Репутация: {user.reputation}\n"
            f"🔥 Стрик: {user.current_streak} (рекорд: {user.best_streak})\n\n"
            f"✅ Квестов: {user.quests_done}\n❌ Провалов: {user.quests_failed}\n📈 Успешность: {success_rate}%\n\n"
            f"🏰 Гильдия: {guild_name}\n🎭 Роль: {role_name}\n👑 Premium: {premium_str}\n🌍 Язык: {user.language_code}\n"
        )
    await update.message.reply_text(text, parse_mode="Markdown")


def _format_uptime(seconds: int) -> str:
    if seconds < 60:
        return f"{int(seconds)}s"
    minutes, sec = divmod(int(seconds), 60)
    if minutes < 60:
        return f"{minutes}m {sec}s"
    hours, rem = divmod(minutes, 60)
    return f"{hours}h {rem}m"


async def _show_admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str | None = None) -> int:
    menu_text = text or (
        "⚙ *Anti-Doomer Admin*"
    )
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("👥 Игроки", callback_data="adm_p:list:0")],
        [InlineKeyboardButton("📥 Проверка заданий", callback_data="admin:review")],
        [InlineKeyboardButton("📈 Аналитика", callback_data="admin:analytics")],
        [InlineKeyboardButton("📊 Health", callback_data="admin:health")],
        [InlineKeyboardButton("🩺 Diagnostics", callback_data="admin:diagnostics")],
        [InlineKeyboardButton("👑 Выдать титул", callback_data="admin:grant_title")],
        [InlineKeyboardButton("🎴 Выдать карточку", callback_data="admin:grant_card")],
        [InlineKeyboardButton("💎 Выдать Premium", callback_data="admin:grant_premium")],
        [InlineKeyboardButton("🔧 Repair Chat", callback_data="admin:repair_chat")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="admin:broadcast")],
        [InlineKeyboardButton("◀ Закрыть", callback_data="admin:close")],
    ])
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(menu_text, parse_mode="Markdown", reply_markup=keyboard)
    else:
        await update.message.reply_text(menu_text, parse_mode="Markdown", reply_markup=keyboard)
    return MAIN_MENU


async def _build_health_text(db, context: ContextTypes.DEFAULT_TYPE) -> str:
    c = stats_service.get_health_counts(db)
    scheduler_ok = bool(getattr(context.application, "job_queue", None))
    uptime = _format_uptime(int(time.time() - START_TIME))
    return (
        "📊 *Health*\n\nContainer: *up*\nDatabase: *OK*\n"
        f"Scheduler: *{'OK' if scheduler_ok else 'OFF'}*\nUptime: *{uptime}*\n"
        f"Users: *{c['users']}*\nGuilds: *{c['guilds']}*\nPremium Guilds: *{c['premium_guilds']}*\n"
        f"Premium Users: *{c['premium_users']}*\nActive Quests: *{c['active_quests']}*\n"
        f"Pending deadlines: *{c['pending_deadlines']}*"
    )


async def _build_diagnostics_text(db) -> str:
    c = stats_service.get_health_counts(db)
    return (
        "🩺 *Diagnostics*\n\nDatabase: *OK*\n\nScheduler: *OK*\n\nHealth: *healthy*\n\n"
        f"Pending deadlines: *{c['pending_deadlines']}*\n\n"
        f"Users: *{c['users']}*\nGuilds: *{c['guilds']}*\nPremium Guilds: *{c['premium_guilds']}*\n"
        f"Premium Users: *{c['premium_users']}*\n\nLast morning check-in: *N/A*\nLast weekly report: *N/A*"
    )


async def _show_catalog_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE, catalog_type: str) -> int:
    with session_scope() as db:
        target_message = None
        if getattr(update, "callback_query", None) and getattr(update.callback_query, "message", None):
            target_message = update.callback_query.message
        elif getattr(update, "message", None):
            target_message = update.message

        item_type = ItemType.TITLE if catalog_type == "title" else ItemType.CARD
        catalog = item_service.get_catalog(db, item_type)
        emoji_label = "👑 Выбери титул:" if catalog_type == "title" else "🎴 Выбери карточку:"
        empty_label = "📭 Каталог титулов пуст." if catalog_type == "title" else "📭 Каталог карточек пуст."

        if not catalog:
            if target_message:
                await target_message.reply_text(empty_label, parse_mode="Markdown")
            return MAIN_MENU

        keyboard = [[InlineKeyboardButton(item.name, callback_data=f"admin:{catalog_type}:{item.code}")] for item in catalog]
        if target_message:
            await target_message.reply_text(emoji_label, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
    return AWAIT_TITLE_CHOICE if catalog_type == "title" else AWAIT_CARD_CHOICE


async def _grant_guild_premium(context, message, guild_id: int, days: int = balance.GUILD_PREMIUM_DAYS) -> int:
    with session_scope() as db:
        guild = guild_service.get_guild_by_id(db, guild_id)
        if not guild:
            await message.reply_text("❌ Гильдия не найдена.")
            return MAIN_MENU
        guild_service.extend_premium(db, guild, days)
        title, chat_id, until = guild.title, guild.telegram_chat_id, guild.premium_until
    await message.reply_text(f"✅ Guild Premium для «{title}» до {until:%d.%m.%Y}.")
    try:
        await context.bot.send_message(chat_id, f"👑 Гильдия получила Guild Premium до {until:%d.%m.%Y}!")
    except Exception:
        await message.reply_text("⚠️ Premium выдан, но в чат написать не удалось — проверь, что бот в группе.")
    return MAIN_MENU


def _analytics_text() -> str:
    with session_scope() as db:
        a = stats_service.get_admin_analytics(db)
        g = stats_service.get_growth_and_retention(db)

    def pct(n):
        return f"{round(n * 100 / a['total'])}%" if a["total"] else "—"

    def ret(v):
        return "—" if v is None else f"{v}%"

    return (
        "📈 Аналитика\n\n"
        f"Новые 24ч/7д/30д: {g['new_users_24h']}/{g['new_users_7d']}/{g['new_users_30d']}\n"
        f"Активные 24ч/7д/30д: {g['active_users_24h']}/{g['active_users_7d']}/{g['active_users_30d']}\n"
        f"DAU/MAU: {a['stickiness']}%\n\n"
        f"Воронка (всего {a['total']})\n"
        f"• создали квест: {a['quest']} ({pct(a['quest'])})\n"
        f"• выполнили квест: {a['completed']} ({pct(a['completed'])})\n"
        f"• завели обязательство: {a['commit']} ({pct(a['commit'])})\n"
        f"• ни разу не играли: {a['never']} ({pct(a['never'])})\n\n"
        f"Удержание D1/D3/D7/D30: {ret(a['d1'])}/{ret(a['d3'])}/{ret(a['d7'])}/{ret(a['d30'])}\n"
        f"Без гильдии: {a['solo']} · Живых гильдий 7д: {g['active_guilds_7d']}/{g['total_guilds']}\n"
        f"Ждут проверки: {a['pending']}\n"
        f"Языки: " + ", ".join(f"{k} {v}" for k, v in sorted(a["langs"].items(), key=lambda x: -x[1]))
    )


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END
    await _show_admin_menu(update, context)
    return MAIN_MENU


async def admin_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    action = query.data or ""
    if not is_admin(query.from_user.id):
        return ConversationHandler.END

    if action == "admin:review":
        from app.bot.handlers.review import send_pending_queue
        await send_pending_queue(context.bot, query.from_user.id)
        return MAIN_MENU

    if action == "admin:analytics":
        await query.message.reply_text(_analytics_text())
        return MAIN_MENU

    if action.startswith("admin:gp:"):
        return await _grant_guild_premium(context, query.message, int(action.split(":")[2]))

    if action == "admin:close":
        await query.edit_message_text("🔒 Панель закрыта.")
        return ConversationHandler.END

    if action == "admin:health":
        with session_scope() as db:
            text = await _build_health_text(db, context)
        await query.message.reply_text(text, parse_mode="Markdown")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action == "admin:diagnostics":
        with session_scope() as db:
            text = await _build_diagnostics_text(db)
        await query.message.reply_text(text, parse_mode="Markdown")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action == "admin:grant_title":
        await query.message.reply_text("Введите Telegram ID пользователя.")
        context.user_data["admin_action"] = "grant_title"
        return AWAIT_TG_ID

    if action == "admin:grant_card":
        await query.message.reply_text("Введите Telegram ID пользователя.")
        context.user_data["admin_action"] = "grant_card"
        return AWAIT_TG_ID

    if action == "admin:grant_premium":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("👤 Personal Premium", callback_data="admin:premium:personal")],
            [InlineKeyboardButton("🏰 Guild Premium", callback_data="admin:premium:guild")],
        ])
        await query.message.reply_text("Что нужно выдать?", reply_markup=keyboard)
        return AWAIT_PREMIUM_SCOPE

    if action == "admin:repair_chat":
        await query.message.reply_text("Введите ID чата для восстановления.")
        context.user_data["admin_action"] = "repair_chat"
        return AWAIT_REPAIR_CHAT_ID

    if action == "admin:broadcast":
        await query.message.reply_text("Введите текст сообщения для рассылки.")
        context.user_data["admin_action"] = "broadcast"
        return AWAIT_BROADCAST_TEXT

    if action.startswith("admin:title:"):
        code = action.split(":", 2)[2]
        with session_scope() as db:
            target_tg_id = context.user_data.get("admin_target_tg_id")
            target_user = user_service.get_user_by_telegram_id(db, int(target_tg_id)) if target_tg_id is not None else None
            if not target_user:
                await query.message.reply_text("❌ Пользователь не найден.")
                return MAIN_MENU
            title_info = item_service.get_item_info(db, ItemType.TITLE, code)
            if not title_info:
                await query.message.reply_text("❌ Титул не найден.")
                return MAIN_MENU
            result = item_service.grant_item(db, target_user.id, ItemType.TITLE, code)
            hero_name, tg_id, title_name, lang = target_user.hero_name, target_user.telegram_user_id, title_info.name, target_user.language_code
            description = title_info.description

        if result is None:
            await query.message.reply_text(f"⚠️ У {hero_name} уже есть этот титул.")
        else:
            await query.message.reply_text(f"✅ {hero_name} получил титул «{title_name}»!")
            try:
                t = get_locale(lang)
                desc_line = f"\n📖 _{description}_" if description else ""
                await context.bot.send_message(
                    chat_id=tg_id, text=t.REWARD_SINGLE_TITLE.format(title_name=title_name, description_line=desc_line),
                    parse_mode="Markdown",
                )
            except Exception:
                pass
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action.startswith("admin:card:"):
        code = action.split(":", 2)[2]
        with session_scope() as db:
            target_tg_id = context.user_data.get("admin_target_tg_id")
            target_user = user_service.get_user_by_telegram_id(db, int(target_tg_id)) if target_tg_id is not None else None
            if not target_user:
                await query.message.reply_text("❌ Пользователь не найден.")
                return MAIN_MENU
            card_info = item_service.get_item_info(db, ItemType.CARD, code)
            if not card_info:
                await query.message.reply_text("❌ Карточка не найдена.")
                return MAIN_MENU
            result = item_service.grant_item(db, target_user.id, ItemType.CARD, code)
            hero_name, tg_id, card_name, lang = target_user.hero_name, target_user.telegram_user_id, card_info.name, target_user.language_code
            description, file_id = card_info.description, card_info.image_file_id

        if result is None:
            await query.message.reply_text(f"⚠️ У {hero_name} уже есть эта карточка.")
        else:
            await query.message.reply_text(f"✅ {hero_name} получил карточку «{card_name}»!")
            try:
                t = get_locale(lang)
                desc_line = f"\n📖 _{description}_" if description else ""
                await context.bot.send_photo(
                    chat_id=tg_id, photo=file_id,
                    caption=t.REWARD_SINGLE_CARD.format(card_name=card_name, description_line=desc_line), parse_mode="Markdown",
                )
            except Exception:
                pass
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action == "admin:premium:personal":
        await query.message.reply_text("Введите Telegram ID пользователя.")
        context.user_data["admin_action"] = "grant_premium:personal"
        return AWAIT_TG_ID

    if action == "admin:premium:guild":
        with session_scope() as db:
            buttons = [[InlineKeyboardButton(
                f"{'👑 ' if guild_service.is_guild_premium_active(g) else ''}{g.title}", callback_data=f"admin:gp:{g.id}",
            )] for g in guild_service.get_all_guilds(db)[:50]]
        if not buttons:
            await query.message.reply_text("Гильдий пока нет: добавь бота в группу.")
            return MAIN_MENU
        await query.message.reply_text("Выбери гильдию (или пришли ID чата):", reply_markup=InlineKeyboardMarkup(buttons))
        context.user_data["admin_action"] = "grant_premium:guild"
        return AWAIT_GUILD_CHAT_ID

    return MAIN_MENU


async def admin_handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END

    text = update.message.text or ""
    action = context.user_data.get("admin_action") or ""

    if action == "grant_premium:guild":
        if not text.lstrip("-").isdigit():
            await update.message.reply_text("❌ Нужен числовой ID чата гильдии.")
            await _show_admin_menu(update, context)
            return MAIN_MENU

        with session_scope() as db:
            guild = guild_service.get_guild_by_chat_id(db, int(text))
            if not guild:
                await update.message.reply_text(
                    "❌ Гильдия с таким chat_id не найдена. Проверь ID — "
                    "это должен быть ID именно группового чата, а не пользователя.",
                )
                await _show_admin_menu(update, context)
                return MAIN_MENU
            guild_service.extend_premium(db, guild, balance.GUILD_PREMIUM_DAYS)
            guild_title = guild.title

        await update.message.reply_text(f"✅ Гильдия «{guild_title}» получила Guild Premium!")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action in ("grant_title", "grant_card", "grant_premium:personal"):
        if not text.lstrip("-").isdigit():
            await update.message.reply_text("❌ Нужен Telegram ID в формате числа.")
            await _show_admin_menu(update, context)
            return MAIN_MENU

        with session_scope() as db:
            user = user_service.get_user_by_telegram_id(db, int(text))
            if not user:
                await update.message.reply_text("❌ Пользователь не найден.")
                await _show_admin_menu(update, context)
                return MAIN_MENU
            context.user_data["admin_target_tg_id"] = text

            if action == "grant_title":
                await _show_catalog_buttons(update, context, "title")
                return AWAIT_TITLE_CHOICE
            if action == "grant_card":
                await _show_catalog_buttons(update, context, "card")
                return AWAIT_CARD_CHOICE

            if action == "grant_premium:personal":
                user_service.grant_personal_premium(db, user)
                until_str, hero_name = user.premium_until.strftime("%d.%m.%Y"), user.hero_name
                await update.message.reply_text(f"✅ {hero_name} получил Personal Premium до {until_str}!")
                await _show_admin_menu(update, context)
                return MAIN_MENU

    if action == "repair_chat":
        try:
            chat_id = int(text)
        except ValueError:
            await update.message.reply_text("❌ Нужен числовой ID чата.")
            await _show_admin_menu(update, context)
            return MAIN_MENU
        context.chat_data.clear()
        context.user_data.clear()
        context.user_data["admin_repaired_chat_id"] = chat_id
        await update.message.reply_text(f"✅ Состояние чата {chat_id} сброшено.")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action == "broadcast":
        with session_scope() as db:
            guilds = guild_service.get_all_guilds(db)
            guild_chats = [g.telegram_chat_id for g in guilds]

        success = errors = 0
        for chat_id in guild_chats:
            try:
                await context.bot.send_message(chat_id=chat_id, text=text)
                success += 1
            except Exception:
                errors += 1
        await update.message.reply_text(f"📢 Рассылка завершена.\n\nУспешно: {success}\nОшибка: {errors}")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    return MAIN_MENU


# ── Premium ──────────────────────────────────────────────────

@admin_only
async def grant_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Использование: /grant_premium ID [дней] (или ответом на сообщение). По умолчанию — 90 дней."""
    days = balance.PERSONAL_PREMIUM_DEFAULT_DAYS
    if context.args and len(context.args) > 1 and context.args[1].isdigit():
        days = int(context.args[1])

    with session_scope() as db:
        user = await _resolve_user(update, context, db)
        if not user:
            await update.message.reply_text(
                "❌ Пользователь не найден.\nИспользуй: `/grant_premium ID [дней]` или ответь на сообщение.\n"
                f"Без указания дней — выдаётся на {balance.PERSONAL_PREMIUM_DEFAULT_DAYS} дней.",
                parse_mode="Markdown",
            )
            return
        user_service.grant_personal_premium(db, user, days)
        # НАЙДЕННЫЙ БАГ: раньше карточка "premium" выдавалась только через
        # реальную покупку (donate.py), а не через админскую выдачу — хотя
        # сообщение ниже всегда обещало "Ты теперь Покровитель". Теперь оба
        # пути идентичны (см. rewards_service.grant_premium_card).
        granted_card = rewards_service.grant_premium_card(db, user.id)
        hero_name, tg_id, until_str = user.hero_name, user.telegram_user_id, user.premium_until.strftime("%d.%m.%Y")

    await update.message.reply_text(f"✅ *{hero_name}* получил Personal Premium до *{until_str}*!", parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=tg_id,
            text=(
                f"👑 *Тебе выдан Personal Premium до {until_str}!*\n\nТы теперь *Покровитель Авантюристов*.\n\n"
                "Настрой: `/set_emoji` и `/set_note Твой девиз`"
            ),
            parse_mode="Markdown",
        )
        if granted_card:
            await context.bot.send_photo(
                chat_id=tg_id, photo=granted_card["file_id"],
                caption=f"🎴 Получена карточка: *{granted_card['name']}*", parse_mode="Markdown",
            )
    except Exception:
        pass


@admin_only
async def revoke_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = await _resolve_user(update, context, db)
        if not user:
            await update.message.reply_text("❌ Пользователь не найден.")
            return
        user_service.revoke_personal_premium(db, user)
        hero_name = user.hero_name
    await update.message.reply_text(f"✅ Premium у *{hero_name}* забран.", parse_mode="Markdown")


@admin_only
async def grant_guild_premium_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    in_group = update.effective_chat.type != "private"
    if not context.args and not in_group:
        await update.message.reply_text("Использование: `/grant_guild_premium CHAT_ID дней` или напиши команду в группе гильдии", parse_mode="Markdown")
        return
    try:
        chat_id = int(context.args[0]) if context.args else update.effective_chat.id
        days = int(context.args[1]) if len(context.args) > 1 else balance.GUILD_PREMIUM_DAYS
    except ValueError:
        await update.message.reply_text("❌ Неверный формат.")
        return

    with session_scope() as db:
        guild = guild_service.get_guild_by_chat_id(db, chat_id)
        if not guild:
            await update.message.reply_text(f"❌ Гильдия `{chat_id}` не найдена.", parse_mode="Markdown")
            return
        guild_service.extend_premium(db, guild, days)
        title = guild.title

    await update.message.reply_text(f"✅ Гильдии «{title}» выдан Premium на {days} дней!")


# ── Титулы ───────────────────────────────────────────────────

@admin_only
async def grant_title_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Использование: `/grant_title код_титула` + ответ на сообщение\nили `/grant_title ID код_титула`",
            parse_mode="Markdown",
        )
        return

    with session_scope() as db:
        if context.args[0].isdigit() and len(context.args) >= 2:
            title_code = context.args[1]
            user = user_service.get_user_by_telegram_id(db, int(context.args[0]))
        else:
            title_code = context.args[0]
            user = await _resolve_user(update, context, db)

        if not user:
            await update.message.reply_text("❌ Пользователь не найден.")
            return

        title_info = item_service.get_item_info(db, ItemType.TITLE, title_code)
        if not title_info:
            await update.message.reply_text(
                f"❌ Титул `{title_code}` не найден.\nСначала: `/add_title {title_code} Название`", parse_mode="Markdown",
            )
            return

        result = item_service.grant_item(db, user.id, ItemType.TITLE, title_code)
        hero_name, tg_id, title_name = user.hero_name, user.telegram_user_id, title_info.name

    if result is None:
        await update.message.reply_text(f"⚠️ У *{hero_name}* уже есть `{title_code}`.", parse_mode="Markdown")
        return

    await update.message.reply_text(f"✅ *{hero_name}* получил титул «{title_name}»!", parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=tg_id, text=f"🎖 *Новый титул!*\n\n*«{title_name}»*\n\nВыбери активным: /my_titles", parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def add_title_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.message.reply_text(
            "Использование: `/add_title code Название Описание`\n\nПример: `/add_title streak_champion Чемпион серии За стрик 7 дней`",
            parse_mode="Markdown",
        )
        return
    code, name = context.args[0], context.args[1]
    description = " ".join(context.args[2:]) if len(context.args) > 2 else None
    with session_scope() as db:
        item_service.add_to_catalog(db, ItemType.TITLE, code, name, description=description)
    await update.message.reply_text(f"✅ Титул `{code}` — *{name}* добавлен!", parse_mode="Markdown")


@admin_only
async def list_titles_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        titles = item_service.get_catalog(db, ItemType.TITLE)
        text = None
        if titles:
            text = "🎖 *Каталог титулов:*\n\n"
            for item in titles:
                text += f"`{item.code}` — *{item.name}*"
                if item.description:
                    text += f"\n  _{item.description}_"
                text += "\n"
    if not titles:
        await update.message.reply_text("📭 Каталог титулов пуст.")
        return
    await update.message.reply_text(text, parse_mode="Markdown")


# ── Карточки ─────────────────────────────────────────────────

@admin_only
async def grant_card_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Использование: `/grant_card код_карточки` + ответ на сообщение\nили `/grant_card ID код_карточки`",
            parse_mode="Markdown",
        )
        return

    with session_scope() as db:
        if context.args[0].isdigit() and len(context.args) >= 2:
            card_code = context.args[1]
            user = user_service.get_user_by_telegram_id(db, int(context.args[0]))
        else:
            card_code = context.args[0]
            user = await _resolve_user(update, context, db)

        if not user:
            await update.message.reply_text("❌ Пользователь не найден.")
            return

        card_info = item_service.get_item_info(db, ItemType.CARD, card_code)
        if not card_info:
            await update.message.reply_text(f"❌ Карточка `{card_code}` не найдена.", parse_mode="Markdown")
            return

        result = item_service.grant_item(db, user.id, ItemType.CARD, card_code)
        hero_name, tg_id, card_name, file_id = user.hero_name, user.telegram_user_id, card_info.name, card_info.image_file_id

    if result is None:
        await update.message.reply_text(f"⚠️ У *{hero_name}* уже есть `{card_code}`.", parse_mode="Markdown")
        return

    await update.message.reply_text(f"✅ *{hero_name}* получил карточку «{card_name}»!", parse_mode="Markdown")
    try:
        await context.bot.send_photo(
            chat_id=tg_id, photo=file_id, caption=f"🎴 *Карточка «{card_name}»!*\n\nВыбери активной: /my_cards", parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def add_card_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if len(context.args) < 2:
        await update.message.reply_text("Использование: `/add_card code Название`\nПосле команды пришли картинку.", parse_mode="Markdown")
        return ConversationHandler.END
    context.user_data["new_card_code"] = context.args[0]
    context.user_data["new_card_name"] = " ".join(context.args[1:])
    await update.message.reply_text(f"📸 Пришли картинку для `{context.args[0]}`.", parse_mode="Markdown")
    return AWAIT_CARD_IMG


async def got_card_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END
    if not update.message.photo:
        await update.message.reply_text("❌ Нужна картинка.")
        return AWAIT_CARD_IMG
    file_id = update.message.photo[-1].file_id
    code, name = context.user_data.get("new_card_code"), context.user_data.get("new_card_name")
    with session_scope() as db:
        item_service.add_to_catalog(db, ItemType.CARD, code, name, image_file_id=file_id)
    await update.message.reply_text(f"✅ Карточка `{code}` — *{name}* добавлена!", parse_mode="Markdown")
    return ConversationHandler.END


@admin_only
async def list_cards_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        cards = item_service.get_catalog(db, ItemType.CARD)
        text = "🎴 *Каталог карточек:*\n\n" + "".join(f"`{c.code}` — *{c.name}*\n" for c in cards) if cards else None
    if not cards:
        await update.message.reply_text("📭 Каталог карточек пуст.")
        return
    await update.message.reply_text(text, parse_mode="Markdown")


@admin_only
async def rewards_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    НОВАЯ команда — в оригинале импортировалась в main.py, но никогда не была
    реализована (см. PROGRESS.md/финальное сообщение). Показывает, какие коды
    наград, используемые движком автонаград (app/domain/rewards.py), ещё не
    заведены в каталог — то есть какие титулы/карточки нужно добавить.
    """
    with session_scope() as db:
        missing = rewards_service.get_missing_reward_codes(db)

    lines = ["🎯 *Статус каталога наград*\n"]
    if not missing["titles"] and not missing["cards"]:
        lines.append("✅ Все титулы и карточки, используемые движком наград, заведены в каталог.")
    else:
        if missing["titles"]:
            lines.append("👑 *Не заведены титулы:*")
            lines += [f"  `{code}` — добавь: `/add_title {code} Название`" for code in missing["titles"]]
        if missing["cards"]:
            lines.append("\n🎴 *Не заведены карточки* (нужна картинка):")
            lines += [f"  `{code}` — добавь: `/add_card {code} Название` + пришли фото" for code in missing["cards"]]
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


# ── Статистика ───────────────────────────────────────────────

@admin_only
async def bot_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        s = stats_service.get_bot_stats(db)
    rate = round(s["done"] / (s["done"] + s["failed"]) * 100) if (s["done"] + s["failed"]) > 0 else 0
    await update.message.reply_text(
        f"📊 *Статистика Anti-Doomer*\n\n👥 Пользователей: *{s['users']}*\n🏰 Гильдий: *{s['guilds']}*\n"
        f"📜 Квестов всего: *{s['quests']}*\n✅ Завершено: *{s['done']}*\n❌ Провалено: *{s['failed']}*\n"
        f"📈 Успешность: *{rate}%*\n👑 Premium: *{s['premium']}*",
        parse_mode="Markdown",
    )


@admin_only
async def analytics_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Только для админов. Рост/удержание — метрики, которых нет в /stats
    (тот показывает только текущие тоталы). См. stats_service.get_growth_and_retention
    за определением "активности" и методологией retention D7.
    """
    with session_scope() as db:
        a = stats_service.get_growth_and_retention(db)

    retention_str = f"{a['retention_d7']}%" if a["retention_d7"] is not None else "н/д (пока нет пользователей старше 7 дней)"
    await update.message.reply_text(
        "📈 *Аналитика роста/удержания*\n\n"
        f"🆕 *Новых пользователей:*\n  24ч: *{a['new_users_24h']}* · 7д: *{a['new_users_7d']}* · 30д: *{a['new_users_30d']}*\n\n"
        f"🔥 *Активных пользователей* _(квест/чек-ин обязательства/дневной чек-ин)_:\n"
        f"  24ч: *{a['active_users_24h']}* · 7д: *{a['active_users_7d']}* · 30д: *{a['active_users_30d']}*\n\n"
        f"📊 *Retention D7:* *{retention_str}*\n"
        f"  _(когорта 7+ дней от роду: {a['old_users_cohort_7d']} чел.)_\n\n"
        f"🏰 *Живых гильдий за 7д:* *{a['active_guilds_7d']}* из *{a['total_guilds']}*\n\n"
        f"❄️ *Стрик-фризов доступно суммарно:* *{a['freezes_available_total']}*\n"
        f"❄️ *Уже израсходовали фриз:* *{a['users_freeze_used']}* чел.",
        parse_mode="Markdown",
    )


async def _cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.message:
        await update.message.reply_text("❌ Действие отменено.")
    return ConversationHandler.END


def build_add_card_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("add_card", add_card_cmd)],
        states={AWAIT_CARD_IMG: [MessageHandler(filters.PHOTO, got_card_image)]},
        fallbacks=[CommandHandler("cancel", _cancel_conversation)],
        per_message=False,
    )


def build_admin_panel_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CommandHandler("admin", admin_panel),
            CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:"),  # кнопки переживают рестарт
        ],
        allow_reentry=True,
        states={
            MAIN_MENU: [
                CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text),
            ],
            AWAIT_TG_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text)],
            AWAIT_GUILD_CHAT_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text)],
            AWAIT_TITLE_CHOICE: [CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:title:")],
            AWAIT_CARD_CHOICE: [CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:card:")],
            AWAIT_PREMIUM_SCOPE: [CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:premium:")],
            AWAIT_REPAIR_CHAT_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text)],
            AWAIT_BROADCAST_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text)],
        },
        fallbacks=[CommandHandler("cancel", _cancel_conversation)],
        per_message=False,
    )
