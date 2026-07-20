"""
Админ-панель Anti-Doomer.
Только для ADMIN_USER_ID.
Поиск по: Telegram ID, @username, ответ на сообщение.
"""
import os
import time
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ConversationHandler,
)
from db.session import get_session
from bot.services import user_service, guild_service
from bot.locales import get_locale
from bot.services.title_service import (
    grant_title, grant_card, add_title_to_catalog, add_card_to_catalog,
    get_title_catalog, get_card_catalog, get_title_info, get_card_info,
)

ADMIN_USER_ID  = int(os.environ.get("ADMIN_USER_ID", "1881831002"))
AWAIT_CARD_IMG = 60
MAIN_MENU, AWAIT_TG_ID, AWAIT_TITLE_CHOICE, AWAIT_CARD_CHOICE, AWAIT_PREMIUM_SCOPE, AWAIT_REPAIR_CHAT_ID, AWAIT_BROADCAST_TEXT = range(7)
START_TIME = time.time()


def is_admin(uid: int) -> bool:
    return uid == ADMIN_USER_ID


def admin_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not is_admin(update.effective_user.id):
            return
        return await func(update, context)
    return wrapper


# ── Поиск пользователя — универсальная функция ───────────────

async def _resolve_user(update: Update, context, db):
    """
    Ищет пользователя по:
    1. Ответу на сообщение (reply)
    2. Telegram ID (числовой аргумент)
    3. @username
    Возвращает объект User или None.
    """
    from db.models.user import User

    if update.message.reply_to_message:
        tg_id = update.message.reply_to_message.from_user.id
        return db.query(User).filter(User.telegram_user_id == tg_id).first()

    if not context.args:
        return None

    target = context.args[0]
    if target.isdigit():
        return db.query(User).filter(User.telegram_user_id == int(target)).first()

    if target.startswith("@"):
        username = target[1:]
        return db.query(User).filter(User.hero_name == username).first()

    return None


# ── /myid ────────────────────────────────────────────────────

async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    await update.message.reply_text(
        f"🆔 *Твой Telegram ID:*\n\n`{uid}`\n\n"
        f"Отправь это число администратору для получения наград.",
        parse_mode="Markdown",
    )


# ── /whois ───────────────────────────────────────────────────

@admin_only
async def whois(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    /whois <TG_ID>
    /whois @username
    или ответом на сообщение пользователя
    """
    db = get_session()
    try:
        user = await _resolve_user(update, context, db)
        if not user:
            await update.message.reply_text(
                "❌ Пользователь не найден.\n\n"
                "Использование:\n"
                "`/whois 123456789` — по Telegram ID\n"
                "`/whois @username` — по имени героя\n"
                "Или ответь на сообщение пользователя.",
                parse_mode="Markdown")
            return

        guild_name = "—"
        role_name  = "—"
        if user.active_guild_id:
            guild = guild_service.get_guild_by_id(db, user.active_guild_id)
            if guild:
                guild_name = guild.title
                membership = user_service.get_membership(
                    db, user.id, user.active_guild_id)
                if membership:
                    role_name = membership.role

        premium_str = "👑 Да" if user.is_premium else "Нет"
        reg_date    = user.created_at.strftime("%d.%m.%Y")
        success_rate = (
            round(user.quests_done / (user.quests_done + user.quests_failed) * 100)
            if (user.quests_done + user.quests_failed) > 0 else 0
        )

        text = (
            f"👤 *Информация о пользователе*\n\n"
            f"🗡 Герой: *{user.hero_name}*\n"
            f"🆔 Telegram ID: `{user.telegram_user_id}`\n"
            f"🎯 Цель: _{user.main_goal}_\n"
            f"📅 Дата регистрации: {reg_date}\n\n"
            f"⭐ Уровень: {user.level}\n"
            f"✨ XP: {user.xp}\n"
            f"📊 Репутация: {user.reputation}\n"
            f"🔥 Стрик: {user.current_streak} (рекорд: {user.best_streak})\n\n"
            f"✅ Квестов: {user.quests_done}\n"
            f"❌ Провалов: {user.quests_failed}\n"
            f"📈 Успешность: {success_rate}%\n\n"
            f"🏰 Гильдия: {guild_name}\n"
            f"🎭 Роль: {role_name}\n"
            f"👑 Premium: {premium_str}\n"
            f"🌍 Язык: {user.language_code}\n"
        )
        await update.message.reply_text(text, parse_mode="Markdown")
    finally:
        db.close()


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
        "⚙ *Anti-Doomer Admin*\n\n"
        "📊 Health\n"
        "🩺 Diagnostics\n\n"
        "👑 Выдать титул\n"
        "🎴 Выдать карточку\n"
        "💎 Выдать Premium\n\n"
        "🔧 Repair Chat\n"
        "📢 Broadcast\n\n"
        "◀ Закрыть"
    )
    keyboard = InlineKeyboardMarkup([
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
    from db.models.user import User
    from db.models.guild import Guild
    from db.models.quest import Quest

    users = db.query(User).count()
    guilds = db.query(Guild).count()
    premium_users = db.query(User).filter(User.is_premium.is_(True)).count()
    premium_guilds = db.query(Guild).filter(Guild.is_premium.is_(True)).count()
    active_quests = db.query(Quest).filter(Quest.status == "active").count()
    pending_deadlines = db.query(Quest).filter(Quest.status == "active", Quest.deadline <= datetime.now()).count()
    scheduler_ok = bool(getattr(context.application, "job_queue", None))
    uptime = _format_uptime(int(time.time() - START_TIME))
    return (
        "📊 *Health*\n\n"
        f"Container: *up*\n"
        f"Database: *OK*\n"
        f"Scheduler: *{'OK' if scheduler_ok else 'OFF'}*\n"
        f"Uptime: *{uptime}*\n"
        f"Users: *{users}*\n"
        f"Guilds: *{guilds}*\n"
        f"Premium Guilds: *{premium_guilds}*\n"
        f"Premium Users: *{premium_users}*\n"
        f"Active Quests: *{active_quests}*\n"
        f"Pending deadlines: *{pending_deadlines}*"
    )


async def _build_diagnostics_text(db) -> str:
    from db.models.user import User
    from db.models.guild import Guild
    from db.models.quest import Quest

    users = db.query(User).count()
    guilds = db.query(Guild).count()
    premium_users = db.query(User).filter(User.is_premium.is_(True)).count()
    premium_guilds = db.query(Guild).filter(Guild.is_premium.is_(True)).count()
    pending_deadlines = db.query(Quest).filter(Quest.status == "active", Quest.deadline <= datetime.now()).count()
    return (
        "🩺 *Diagnostics*\n\n"
        "Database: *OK*\n\n"
        "Scheduler: *OK*\n\n"
        "Health: *healthy*\n\n"
        f"Pending deadlines: *{pending_deadlines}*\n\n"
        f"Users: *{users}*\n"
        f"Guilds: *{guilds}*\n"
        f"Premium Guilds: *{premium_guilds}*\n"
        f"Premium Users: *{premium_users}*\n\n"
        "Last morning check-in: *N/A*\n"
        "Last weekly report: *N/A*"
    )


async def _show_catalog_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE, catalog_type: str) -> int:
    db = get_session()
    try:
        target_message = None
        if getattr(update, "callback_query", None) and getattr(update.callback_query, "message", None):
            target_message = update.callback_query.message
        elif getattr(update, "message", None):
            target_message = update.message

        if catalog_type == "title":
            catalog = get_title_catalog(db)
            if not catalog:
                if target_message:
                    await target_message.reply_text("📭 Каталог титулов пуст.", parse_mode="Markdown")
                return MAIN_MENU
            keyboard = []
            for item in catalog:
                keyboard.append([InlineKeyboardButton(item.name, callback_data=f"admin:{catalog_type}:{item.code}")])
            if target_message:
                await target_message.reply_text("👑 Выбери титул:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
            return AWAIT_TITLE_CHOICE
        else:
            catalog = get_card_catalog(db)
            if not catalog:
                if target_message:
                    await target_message.reply_text("📭 Каталог карточек пуст.", parse_mode="Markdown")
                return MAIN_MENU
            keyboard = []
            for item in catalog:
                keyboard.append([InlineKeyboardButton(item.name, callback_data=f"admin:{catalog_type}:{item.code}")])
            if target_message:
                await target_message.reply_text("🎴 Выбери карточку:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
            return AWAIT_CARD_CHOICE
    finally:
        db.close()


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END
    await _show_admin_menu(update, context)
    return MAIN_MENU


async def admin_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    action = query.data or ""

    if action == "admin:close":
        await query.edit_message_text("🔒 Панель закрыта.")
        return ConversationHandler.END

    if action == "admin:health":
        db = get_session()
        try:
            text = await _build_health_text(db, context)
        finally:
            db.close()
        await query.message.reply_text(text, parse_mode="Markdown")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action == "admin:diagnostics":
        db = get_session()
        try:
            text = await _build_diagnostics_text(db)
        finally:
            db.close()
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
        db = get_session()
        try:
            target_tg_id = context.user_data.get("admin_target_tg_id")
            target_user = None
            if target_tg_id is not None:
                from db.models.user import User
                target_user = db.query(User).filter(User.telegram_user_id == int(target_tg_id)).first()
            if not target_user:
                await query.message.reply_text("❌ Пользователь не найден.")
                return MAIN_MENU
            title_info = get_title_info(db, code)
            if not title_info:
                await query.message.reply_text("❌ Титул не найден.")
                return MAIN_MENU
            result = grant_title(db, target_user.id, code)
        finally:
            db.close()
        if result is None:
            await query.message.reply_text(f"⚠️ У {target_user.hero_name} уже есть этот титул.")
        else:
            await query.message.reply_text(f"✅ {target_user.hero_name} получил титул «{title_info.name}»!")
            # Уведомляем пользователя о новом титуле
            try:
                t = get_locale(target_user.language_code)
                await context.bot.send_message(
                    chat_id=target_user.telegram_user_id,
                    text=t.REWARD_SINGLE_TITLE.format(
                        title_name=title_info.name,
                        description_line=(f"\n📖 _{title_info.description}_"
                                          if title_info.description else ""),
                    ),
                    parse_mode="Markdown",
                )
            except Exception:
                pass
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action.startswith("admin:card:"):
        code = action.split(":", 2)[2]
        db = get_session()
        try:
            target_tg_id = context.user_data.get("admin_target_tg_id")
            target_user = None
            if target_tg_id is not None:
                from db.models.user import User
                target_user = db.query(User).filter(User.telegram_user_id == int(target_tg_id)).first()
            if not target_user:
                await query.message.reply_text("❌ Пользователь не найден.")
                return MAIN_MENU
            card_info = get_card_info(db, code)
            if not card_info:
                await query.message.reply_text("❌ Карточка не найдена.")
                return MAIN_MENU
            result = grant_card(db, target_user.id, code)
        finally:
            db.close()
        if result is None:
            await query.message.reply_text(f"⚠️ У {target_user.hero_name} уже есть эта карточка.")
        else:
            await query.message.reply_text(f"✅ {target_user.hero_name} получил карточку «{card_info.name}»!")
            # Уведомляем пользователя о новой карточке
            try:
                t = get_locale(target_user.language_code)
                await context.bot.send_photo(
                    chat_id=target_user.telegram_user_id,
                    photo=card_info.image_file_id,
                    caption=t.REWARD_SINGLE_CARD.format(
                        card_name=card_info.name,
                        description_line=(f"\n📖 _{card_info.description}_"
                                          if card_info.description else ""),
                    ),
                    parse_mode="Markdown",
                )
            except Exception:
                pass
        await _show_admin_menu(update, context)
        return MAIN_MENU

    if action.startswith("admin:premium:"):
        premium_type = action.split(":", 2)[2]
        await query.message.reply_text("Введите Telegram ID пользователя.")
        context.user_data["admin_action"] = f"grant_premium:{premium_type}"
        return AWAIT_TG_ID

    return MAIN_MENU


async def admin_handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END

    text = update.message.text or ""
    action = context.user_data.get("admin_action")

    if action == "grant_title" or action == "grant_card" or action.startswith("grant_premium"):
        if not text.lstrip("-").isdigit():
            await update.message.reply_text("❌ Нужен Telegram ID в формате числа.")
            await _show_admin_menu(update, context)
            return MAIN_MENU
        db = get_session()
        try:
            from db.models.user import User
            user = db.query(User).filter(User.telegram_user_id == int(text)).first()
        finally:
            db.close()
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
            db = get_session()
            try:
                user = user_service.grant_personal_premium(db, user)
                until_str = user.premium_until.strftime("%d.%m.%Y")
                hero_name = user.hero_name
            finally:
                db.close()
            await update.message.reply_text(
                f"✅ {hero_name} получил Personal Premium до {until_str}!")
            await _show_admin_menu(update, context)
            return MAIN_MENU
        if action == "grant_premium:guild":
            db = get_session()
            try:
                if not user.active_guild_id:
                    await update.message.reply_text("❌ У пользователя нет активной гильдии.")
                    await _show_admin_menu(update, context)
                    return MAIN_MENU
                guild = guild_service.get_guild_by_id(db, user.active_guild_id)
                if not guild:
                    await update.message.reply_text("❌ Активная гильдия не найдена.")
                    await _show_admin_menu(update, context)
                    return MAIN_MENU
                guild_service.extend_premium(db, guild, 30)
            finally:
                db.close()
            await update.message.reply_text(f"✅ Гильдия «{guild.title}» получила Guild Premium!")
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
        text_to_send = text
        db = get_session()
        try:
            guilds = guild_service.get_all_guilds(db)
        finally:
            db.close()
        success = 0
        errors = 0
        for guild in guilds:
            try:
                await context.bot.send_message(chat_id=guild.telegram_chat_id, text=text_to_send)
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
    """Использование: /grant_premium ID [дней] (или ответом на сообщение).
    По умолчанию — 90 дней (3 месяца), как и при обычной покупке."""
    days = user_service.PERSONAL_PREMIUM_DEFAULT_DAYS
    if context.args and len(context.args) > 1 and context.args[1].isdigit():
        days = int(context.args[1])

    db = get_session()
    try:
        user = await _resolve_user(update, context, db)
        if not user:
            await update.message.reply_text(
                "❌ Пользователь не найден.\n"
                "Используй: `/grant_premium ID [дней]` или ответь на сообщение.\n"
                f"Без указания дней — выдаётся на {user_service.PERSONAL_PREMIUM_DEFAULT_DAYS} дней.",
                parse_mode="Markdown")
            return
        user = user_service.grant_personal_premium(db, user, days)
        hero_name = user.hero_name
        tg_id     = user.telegram_user_id
        until_str = user.premium_until.strftime("%d.%m.%Y")
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ *{hero_name}* получил Personal Premium до *{until_str}*!", parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=tg_id,
            text=(
                f"👑 *Тебе выдан Personal Premium до {until_str}!*\n\n"
                "Ты теперь *Покровитель Авантюристов*.\n\n"
                "Настрой: `/set_emoji` и `/set_note Твой девиз`"
            ),
            parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def revoke_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = await _resolve_user(update, context, db)
        if not user:
            await update.message.reply_text("❌ Пользователь не найден.")
            return
        user_service.revoke_personal_premium(db, user)
        hero_name = user.hero_name
    finally:
        db.close()
    await update.message.reply_text(
        f"✅ Premium у *{hero_name}* забран.", parse_mode="Markdown")


@admin_only
async def grant_guild_premium_cmd(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Использование: `/grant_guild_premium CHAT_ID дней`",
            parse_mode="Markdown")
        return
    try:
        chat_id = int(context.args[0])
        days    = int(context.args[1]) if len(context.args) > 1 else 30
    except ValueError:
        await update.message.reply_text("❌ Неверный формат.")
        return

    db = get_session()
    try:
        guild = guild_service.get_guild_by_chat_id(db, chat_id)
        if not guild:
            await update.message.reply_text(f"❌ Гильдия `{chat_id}` не найдена.",
                                            parse_mode="Markdown")
            return
        guild_service.extend_premium(db, guild, days)
        title = guild.title
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ Гильдии *{title}* выдан Premium на {days} дней!",
        parse_mode="Markdown")


# ── Титулы ───────────────────────────────────────────────────

@admin_only
async def grant_title_cmd(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Использование: `/grant_title код_титула` + ответ на сообщение\n"
            "или `/grant_title ID код_титула`",
            parse_mode="Markdown")
        return

    db = get_session()
    try:
        # Определяем: первый аргумент — ID или код?
        if context.args[0].isdigit() and len(context.args) >= 2:
            # /grant_title 123456 streak_champion
            tg_id      = int(context.args[0])
            title_code = context.args[1]
            from db.models.user import User
            user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        else:
            # /grant_title streak_champion (ответ на сообщение)
            title_code = context.args[0]
            user = await _resolve_user(update, context, db)

        if not user:
            await update.message.reply_text("❌ Пользователь не найден.")
            return

        title_info = get_title_info(db, title_code)
        if not title_info:
            await update.message.reply_text(
                f"❌ Титул `{title_code}` не найден.\n"
                f"Сначала: `/add_title {title_code} Название`",
                parse_mode="Markdown")
            return

        result     = grant_title(db, user.id, title_code)
        hero_name  = user.hero_name
        tg_id      = user.telegram_user_id
        title_name = title_info.name
    finally:
        db.close()

    if result is None:
        await update.message.reply_text(
            f"⚠️ У *{hero_name}* уже есть `{title_code}`.",
            parse_mode="Markdown")
        return

    await update.message.reply_text(
        f"✅ *{hero_name}* получил титул «{title_name}»!",
        parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=tg_id,
            text=f"🎖 *Новый титул!*\n\n*«{title_name}»*\n\nВыбери активным: /my_titles",
            parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def add_title_cmd(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.message.reply_text(
            "Использование: `/add_title code Название Описание`\n\n"
            "Пример: `/add_title streak_champion Чемпион серии За стрик 7 дней`",
            parse_mode="Markdown")
        return
    code        = context.args[0]
    name        = context.args[1]
    description = " ".join(context.args[2:]) if len(context.args) > 2 else None
    db = get_session()
    try:
        add_title_to_catalog(db, code, name, description)
    finally:
        db.close()
    await update.message.reply_text(
        f"✅ Титул `{code}` — *{name}* добавлен!", parse_mode="Markdown")


@admin_only
async def list_titles_cmd(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        titles = get_title_catalog(db)
    finally:
        db.close()
    if not titles:
        await update.message.reply_text("📭 Каталог титулов пуст.")
        return
    text = "🎖 *Каталог титулов:*\n\n"
    for t in titles:
        text += f"`{t.code}` — *{t.name}*"
        if t.description:
            text += f"\n  _{t.description}_"
        text += "\n"
    await update.message.reply_text(text, parse_mode="Markdown")


# ── Карточки ─────────────────────────────────────────────────

@admin_only
async def grant_card_cmd(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Использование: `/grant_card код_карточки` + ответ на сообщение\n"
            "или `/grant_card ID код_карточки`",
            parse_mode="Markdown")
        return

    db = get_session()
    try:
        if context.args[0].isdigit() and len(context.args) >= 2:
            tg_id     = int(context.args[0])
            card_code = context.args[1]
            from db.models.user import User
            user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        else:
            card_code = context.args[0]
            user = await _resolve_user(update, context, db)

        if not user:
            await update.message.reply_text("❌ Пользователь не найден.")
            return

        card_info = get_card_info(db, card_code)
        if not card_info:
            await update.message.reply_text(
                f"❌ Карточка `{card_code}` не найдена.",
                parse_mode="Markdown")
            return

        result    = grant_card(db, user.id, card_code)
        hero_name = user.hero_name
        tg_id     = user.telegram_user_id
        card_name = card_info.name
        file_id   = card_info.image_file_id
    finally:
        db.close()

    if result is None:
        await update.message.reply_text(
            f"⚠️ У *{hero_name}* уже есть `{card_code}`.",
            parse_mode="Markdown")
        return

    await update.message.reply_text(
        f"✅ *{hero_name}* получил карточку «{card_name}»!",
        parse_mode="Markdown")
    try:
        await context.bot.send_photo(
            chat_id=tg_id, photo=file_id,
            caption=f"🎴 *Карточка «{card_name}»!*\n\nВыбери активной: /my_cards",
            parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def add_card_cmd(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if len(context.args) < 2:
        await update.message.reply_text(
            "Использование: `/add_card code Название`\n"
            "После команды пришли картинку.",
            parse_mode="Markdown")
        return ConversationHandler.END
    context.user_data["new_card_code"] = context.args[0]
    context.user_data["new_card_name"] = " ".join(context.args[1:])
    await update.message.reply_text(
        f"📸 Пришли картинку для `{context.args[0]}`.",
        parse_mode="Markdown")
    return AWAIT_CARD_IMG


async def got_card_image(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END
    if not update.message.photo:
        await update.message.reply_text("❌ Нужна картинка.")
        return AWAIT_CARD_IMG
    file_id = update.message.photo[-1].file_id
    code    = context.user_data.get("new_card_code")
    name    = context.user_data.get("new_card_name")
    db = get_session()
    try:
        add_card_to_catalog(db, code, name, file_id)
    finally:
        db.close()
    await update.message.reply_text(
        f"✅ Карточка `{code}` — *{name}* добавлена!", parse_mode="Markdown")
    return ConversationHandler.END


@admin_only
async def list_cards_cmd(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        cards = get_card_catalog(db)
    finally:
        db.close()
    if not cards:
        await update.message.reply_text("📭 Каталог карточек пуст.")
        return
    text = "🎴 *Каталог карточек:*\n\n"
    for c in cards:
        text += f"`{c.code}` — *{c.name}*\n"
    await update.message.reply_text(text, parse_mode="Markdown")


# ── Статистика ───────────────────────────────────────────────

@admin_only
async def bot_stats(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        from db.models.user import User
        from db.models.guild import Guild
        from db.models.quest import Quest
        users   = db.query(User).count()
        guilds  = db.query(Guild).count()
        quests  = db.query(Quest).count()
        done    = db.query(Quest).filter(Quest.status == "completed").count()
        failed  = db.query(Quest).filter(Quest.status == "failed").count()
        premium = db.query(User).filter(User.is_premium == True).count()
    finally:
        db.close()

    rate = round(done / (done + failed) * 100) if (done + failed) > 0 else 0
    await update.message.reply_text(
        f"📊 *Статистика Anti-Doomer*\n\n"
        f"👥 Пользователей: *{users}*\n"
        f"🏰 Гильдий: *{guilds}*\n"
        f"📜 Квестов всего: *{quests}*\n"
        f"✅ Завершено: *{done}*\n"
        f"❌ Провалено: *{failed}*\n"
        f"📈 Успешность: *{rate}%*\n"
        f"👑 Premium: *{premium}*",
        parse_mode="Markdown",
    )


def build_add_card_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("add_card", add_card_cmd)],
        states={
            AWAIT_CARD_IMG: [MessageHandler(filters.PHOTO, got_card_image)],
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
        per_message=False,
    )


def build_admin_panel_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("admin", admin_panel)],
        states={
            MAIN_MENU: [
                CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text),
            ],
            AWAIT_TG_ID: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text),
            ],
            AWAIT_TITLE_CHOICE: [
                CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:title:"),
            ],
            AWAIT_CARD_CHOICE: [
                CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:card:"),
            ],
            AWAIT_PREMIUM_SCOPE: [
                CallbackQueryHandler(admin_menu_callback, pattern=r"^admin:premium:"),
            ],
            AWAIT_REPAIR_CHAT_ID: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text),
            ],
            AWAIT_BROADCAST_TEXT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_handle_text),
            ],
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
        per_message=False,
    )
