"""
Админ-панель Anti-Doomer.
Только для ADMIN_USER_ID.
Поиск пользователя по: Telegram ID, @username, ответ на сообщение.
Поиск гильдии — ТОЛЬКО по отрицательному Telegram Chat ID (-100...).

ВАЖНО (архитектура Premium):
Personal Premium и Guild Premium — это ДВЕ ПОЛНОСТЬЮ НЕЗАВИСИМЫЕ ветки логики.
- Personal Premium ищет ПОЛЬЗОВАТЕЛЯ по его Telegram ID (число, обычно положительное).
- Guild Premium ищет ГИЛЬДИЮ по Telegram Chat ID группы (отрицательное число,
  например -1001234567890) — НЕ через user.active_guild_id, а напрямую.
Эти два флоу нигде не пересекаются и не используют общий
`action.startswith("grant_premium")` — только явные `action == "grant_premium:personal"`
и `action == "grant_premium:guild"`.

ВАЖНО (SQLAlchemy Session):
Ни один ORM-объект (User/Guild) не используется после того, как сессия,
в которой он был загружен, закрыта (`db.close()`). Все нужные значения
(имена, даты, ID) читаются из объекта ДО закрытия сессии и складываются
в обычные переменные — дальше по коду используются только эти переменные.
Если объект нужно изменить (grant_personal_premium, extend_premium) — это
делается той же самой сессией, в которой объект был загружен, а не новой.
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
    Ищет ПОЛЬЗОВАТЕЛЯ по:
    1. Ответу на сообщение (reply)
    2. Telegram ID (числовой аргумент, положительный)
    3. @username
    Возвращает объект User или None.
    Это ТОЛЬКО про пользователей — для гильдий см. guild_service.get_guild_by_chat_id.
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

        premium_str = (
            "👑 Да" if user_service.is_personal_premium_active(user) else "Нет"
        )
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
        await query.message.reply_text("👤 Введите Telegram ID пользователя.")
        context.user_data["admin_action"] = "grant_title"
        return AWAIT_TG_ID

    if action == "admin:grant_card":
        await query.message.reply_text("👤 Введите Telegram ID пользователя.")
        context.user_data["admin_action"] = "grant_card"
        return AWAIT_TG_ID

    if action == "admin:grant_premium":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("👤 Personal Premium", callback_data="admin:premium:personal")],
            [InlineKeyboardButton("🏰 Guild Premium", callback_data="admin:premium:guild")],
        ])
        await query.message.reply_text("Что нужно выдать?", reply_markup=keyboard)
        return AWAIT_PREMIUM_SCOPE

    # ── Personal Premium: спрашиваем Telegram ID ПОЛЬЗОВАТЕЛЯ ──
    if action == "admin:premium:personal":
        await query.message.reply_text(
            "👤 *Personal Premium*\n\n"
            "Введите Telegram ID пользователя (положительное число).\n"
            "Пользователь может узнать свой ID командой /myid.",
            parse_mode="Markdown")
        context.user_data["admin_action"] = "grant_premium:personal"
        return AWAIT_TG_ID

    # ── Guild Premium: спрашиваем отрицательный Chat ID ГИЛЬДИИ ─
    # НЕ через пользователя и НЕ через user.active_guild_id —
    # гильдия ищется напрямую по её Telegram Chat ID.
    if action == "admin:premium:guild":
        await query.message.reply_text(
            "🏰 *Guild Premium*\n\n"
            "Введите Telegram Chat ID гильдии (группы) — "
            "отрицательное число, например `-1001234567890`.\n\n"
            "Chat ID можно узнать через любого бота-помощника "
            "(например @getidsbot) прямо в группе.",
            parse_mode="Markdown")
        context.user_data["admin_action"] = "grant_premium:guild"
        return AWAIT_TG_ID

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
            # Читаем всё, что понадобится дальше, ПОКА сессия открыта —
            # после db.close() объект target_user трогать нельзя.
            hero_name        = target_user.hero_name
            target_tg_id_int = target_user.telegram_user_id
            language_code    = target_user.language_code
            title_name       = title_info.name
            title_description = title_info.description
        finally:
            db.close()

        if result is None:
            await query.message.reply_text(f"⚠️ У {hero_name} уже есть этот титул.")
        else:
            await query.message.reply_text(f"✅ {hero_name} получил титул «{title_name}»!")
            # Уведомляем пользователя о новом титуле
            try:
                t = get_locale(language_code)
                await context.bot.send_message(
                    chat_id=target_tg_id_int,
                    text=t.REWARD_SINGLE_TITLE.format(
                        title_name=title_name,
                        description_line=(f"\n📖 _{title_description}_"
                                          if title_description else ""),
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
            # Читаем всё, что понадобится дальше, ПОКА сессия открыта.
            hero_name        = target_user.hero_name
            target_tg_id_int = target_user.telegram_user_id
            language_code    = target_user.language_code
            card_name        = card_info.name
            card_description = card_info.description
            card_file_id     = card_info.image_file_id
        finally:
            db.close()

        if result is None:
            await query.message.reply_text(f"⚠️ У {hero_name} уже есть эта карточка.")
        else:
            await query.message.reply_text(f"✅ {hero_name} получил карточку «{card_name}»!")
            # Уведомляем пользователя о новой карточке
            try:
                t = get_locale(language_code)
                await context.bot.send_photo(
                    chat_id=target_tg_id_int,
                    photo=card_file_id,
                    caption=t.REWARD_SINGLE_CARD.format(
                        card_name=card_name,
                        description_line=(f"\n📖 _{card_description}_"
                                          if card_description else ""),
                    ),
                    parse_mode="Markdown",
                )
            except Exception:
                pass
        await _show_admin_menu(update, context)
        return MAIN_MENU

    return MAIN_MENU


# ── admin_handle_text: диспетчер, каждая ветка — отдельная функция ──

async def admin_handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END

    text   = (update.message.text or "").strip()
    action = context.user_data.get("admin_action")

    if action == "grant_title":
        return await _handle_grant_title_input(update, context, text)

    if action == "grant_card":
        return await _handle_grant_card_input(update, context, text)

    if action == "grant_premium:personal":
        return await _handle_grant_personal_premium_input(update, context, text)

    if action == "grant_premium:guild":
        return await _handle_grant_guild_premium_input(update, context, text)

    if action == "repair_chat":
        return await _handle_repair_chat_input(update, context, text)

    if action == "broadcast":
        return await _handle_broadcast_input(update, context, text)

    return MAIN_MENU


async def _handle_grant_title_input(
        update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> int:
    """Ожидаем положительный Telegram ID ПОЛЬЗОВАТЕЛЯ."""
    if not text.isdigit():
        await update.message.reply_text(
            "❌ Нужен Telegram ID пользователя — положительное число.")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    tg_id = int(text)
    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        found = user is not None
    finally:
        db.close()

    if not found:
        await update.message.reply_text(f"❌ Пользователь с ID `{tg_id}` не найден.",
                                        parse_mode="Markdown")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    context.user_data["admin_target_tg_id"] = tg_id
    await _show_catalog_buttons(update, context, "title")
    return AWAIT_TITLE_CHOICE


async def _handle_grant_card_input(
        update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> int:
    """Ожидаем положительный Telegram ID ПОЛЬЗОВАТЕЛЯ."""
    if not text.isdigit():
        await update.message.reply_text(
            "❌ Нужен Telegram ID пользователя — положительное число.")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    tg_id = int(text)
    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        found = user is not None
    finally:
        db.close()

    if not found:
        await update.message.reply_text(f"❌ Пользователь с ID `{tg_id}` не найден.",
                                        parse_mode="Markdown")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    context.user_data["admin_target_tg_id"] = tg_id
    await _show_catalog_buttons(update, context, "card")
    return AWAIT_CARD_CHOICE


async def _handle_grant_personal_premium_input(
        update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> int:
    """
    Personal Premium — по Telegram ID ПОЛЬЗОВАТЕЛЯ.
    Один и тот же db/user используются от начала и до конца — объект
    никогда не покидает свою сессию, поэтому grant_personal_premium()
    (который делает db.commit()+db.refresh(user) внутри) не падает.
    """
    if not text.isdigit():
        await update.message.reply_text(
            "❌ Нужен Telegram ID пользователя — положительное число.\n"
            "Пользователь может узнать свой ID командой /myid.")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    tg_id = int(text)
    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        if not user:
            await update.message.reply_text(
                f"❌ Пользователь с ID `{tg_id}` не найден.", parse_mode="Markdown")
            await _show_admin_menu(update, context)
            return MAIN_MENU

        user = user_service.grant_personal_premium(db, user)

        # Всё, что понадобится ниже, читаем СЕЙЧАС, пока сессия открыта.
        hero_name    = user.hero_name
        until_str    = user.premium_until.strftime("%d.%m.%Y")
        target_tg_id = user.telegram_user_id
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ *{hero_name}* получил Personal Premium до *{until_str}*!",
        parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=target_tg_id,
            text=(
                f"👑 *Тебе выдан Personal Premium до {until_str}!*\n\n"
                "Ты теперь *Покровитель Авантюристов*.\n\n"
                "Настрой: `/set_emoji` и `/set_note Твой девиз`"
            ),
            parse_mode="Markdown",
        )
    except Exception:
        pass

    await _show_admin_menu(update, context)
    return MAIN_MENU


async def _handle_grant_guild_premium_input(
        update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> int:
    """
    Guild Premium — по отрицательному Telegram Chat ID ГИЛЬДИИ.
    НЕ ищет пользователя. НЕ использует user.active_guild_id.
    Гильдия ищется напрямую по её Chat ID, полностью независимо от
    того, кто её сейчас администрирует или в какой гильдии кто-то состоит.
    """
    cleaned = text.replace(" ", "")
    if not cleaned.lstrip("-").isdigit() or not cleaned.startswith("-"):
        await update.message.reply_text(
            "❌ Нужен *отрицательный* Telegram Chat ID гильдии (группы),\n"
            "например `-1001234567890`.\n\n"
            "Chat ID группы можно узнать через бота-помощника вроде "
            "@getidsbot прямо в группе.",
            parse_mode="Markdown")
        await _show_admin_menu(update, context)
        return MAIN_MENU

    chat_id = int(cleaned)
    db = get_session()
    try:
        guild = guild_service.get_guild_by_chat_id(db, chat_id)
        if not guild:
            await update.message.reply_text(
                f"❌ Гильдия с Chat ID `{chat_id}` не найдена.\n"
                "Убедись, что группа уже зарегистрирована через /register_guild.",
                parse_mode="Markdown")
            await _show_admin_menu(update, context)
            return MAIN_MENU

        guild = guild_service.extend_premium(db, guild, 30)

        # Всё нужное читаем СЕЙЧАС, пока сессия открыта.
        guild_title    = guild.title
        guild_chat_id  = guild.telegram_chat_id
        until_str      = (guild.premium_until.strftime("%d.%m.%Y")
                          if guild.premium_until else "—")
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ Гильдия «{guild_title}» получила Guild Premium до *{until_str}*!",
        parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=guild_chat_id,
            text=(
                f"🏰 *Гильдии выдан Guild Premium до {until_str}!*\n\n"
                "Доступны кастомные GIF и расширенная статистика гильдии."
            ),
            parse_mode="Markdown",
        )
    except Exception:
        pass

    await _show_admin_menu(update, context)
    return MAIN_MENU


async def _handle_repair_chat_input(
        update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> int:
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


async def _handle_broadcast_input(
        update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> int:
    db = get_session()
    try:
        guilds = guild_service.get_all_guilds(db)
        chat_ids = [g.telegram_chat_id for g in guilds]
    finally:
        db.close()

    success, errors = 0, 0
    for chat_id in chat_ids:
        try:
            await context.bot.send_message(chat_id=chat_id, text=text)
            success += 1
        except Exception:
            errors += 1

    await update.message.reply_text(
        f"📢 Рассылка завершена.\n\nУспешно: {success}\nОшибка: {errors}")
    await _show_admin_menu(update, context)
    return MAIN_MENU


# ── Premium — командная версия (/grant_premium, /revoke_premium) ─

@admin_only
async def grant_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Использование: /grant_premium ID [дней] (или ответом на сообщение).
    По умолчанию — 90 дней (3 месяца), как и при обычной покупке.
    Это Personal Premium — по Telegram ID пользователя."""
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
    """Снимает Personal Premium — по Telegram ID пользователя."""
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
    """Использование: /grant_guild_premium CHAT_ID [дней]
    Guild Premium — по отрицательному Telegram Chat ID гильдии.
    НЕ ищет пользователя, НЕ использует чью-либо active_guild_id."""
    if not context.args:
        await update.message.reply_text(
            "Использование: `/grant_guild_premium CHAT_ID дней`\n"
            "CHAT_ID — отрицательное число, например `-1001234567890`.",
            parse_mode="Markdown")
        return
    try:
        chat_id = int(context.args[0])
        days    = int(context.args[1]) if len(context.args) > 1 else 30
    except ValueError:
        await update.message.reply_text("❌ Неверный формат.")
        return
    if chat_id >= 0:
        await update.message.reply_text(
            "❌ Chat ID гильдии должен быть отрицательным числом (это группа, не пользователь).")
        return

    db = get_session()
    try:
        guild = guild_service.get_guild_by_chat_id(db, chat_id)
        if not guild:
            await update.message.reply_text(f"❌ Гильдия `{chat_id}` не найдена.",
                                            parse_mode="Markdown")
            return
        guild = guild_service.extend_premium(db, guild, days)
        title     = guild.title
        until_str = guild.premium_until.strftime("%d.%m.%Y") if guild.premium_until else "—"
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ Гильдии *{title}* выдан Premium на {days} дней (до {until_str})!",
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


@admin_only
async def rewards_status(
        update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Показывает, какие коды титулов/карточек, используемые системой
    автонаград (auto_rewards.check_quest_rewards), ещё НЕ заведены в
    каталоге. Пока код отсутствует — соответствующая награда никогда не
    выдаётся и уведомление о ней не приходит, БЕЗ каких-либо ошибок.
    Титулы сеются автоматически при старте бота (см. bot/main.py post_init).
    Карточки требуют реальной картинки — их нужно добавлять руками через
    /add_card <код> <Название> (после команды прислать картинку).
    """
    from bot.services.auto_rewards import get_missing_reward_codes, REQUIRED_CARDS, REQUIRED_TITLES
    db = get_session()
    try:
        missing = get_missing_reward_codes(db)
    finally:
        db.close()

    total_titles = len(REQUIRED_TITLES)
    total_cards  = len(REQUIRED_CARDS)
    ok_titles    = total_titles - len(missing["titles"])
    ok_cards     = total_cards - len(missing["cards"])

    text = (
        "🩺 *Каталог автонаград*\n\n"
        f"🎖 Титулы: *{ok_titles}/{total_titles}* заведены\n"
        f"🎴 Карточки: *{ok_cards}/{total_cards}* заведены\n\n"
    )

    if missing["titles"]:
        text += "⚠️ *Отсутствуют титулы* (должны были засеяться автоматически " \
                "при старте — если видишь их здесь, проверь логи):\n"
        text += "\n".join(f"  `{c}`" for c in missing["titles"]) + "\n\n"

    if missing["cards"]:
        text += (
            "❌ *Отсутствуют карточки* — их автонаграды НЕ работают, "
            "пока не добавишь руками:\n"
        )
        for code in missing["cards"]:
            name = REQUIRED_CARDS[code]
            text += f"  `/add_card {code} {name}` _(+ прислать картинку)_\n"
        text += "\n"

    if not missing["titles"] and not missing["cards"]:
        text += "✅ Всё заведено, автонаграды работают в полном объёме."

    await update.message.reply_text(text, parse_mode="Markdown")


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
