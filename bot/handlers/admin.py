"""
Админ-панель Anti-Doomer.
Только для ADMIN_USER_ID.
Поиск по: Telegram ID, @username, ответ на сообщение.
"""
import os
from telegram import Update
from telegram.ext import (
    ContextTypes, CommandHandler, MessageHandler,
    filters, ConversationHandler,
)
from db.session import get_session
from bot.services import user_service, guild_service
from bot.services.title_service import (
    grant_title, grant_card, add_title_to_catalog, add_card_to_catalog,
    get_title_catalog, get_card_catalog, get_title_info, get_card_info,
)

ADMIN_USER_ID  = int(os.environ.get("ADMIN_USER_ID", "1881831002"))
AWAIT_CARD_IMG = 60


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

    # 1. Ответ на сообщение
    if update.message.reply_to_message:
        tg_id = update.message.reply_to_message.from_user.id
        return db.query(User).filter(User.telegram_user_id == tg_id).first()

    if not context.args:
        return None

    target = context.args[0]

    # 2. Числовой ID
    if target.isdigit():
        return db.query(User).filter(
            User.telegram_user_id == int(target)).first()

    # 3. @username — ищем через Telegram (getChatMember не даёт нам это,
    #    поэтому ищем по имени героя как fallback)
    if target.startswith("@"):
        username = target[1:]
        # Пробуем найти по hero_name совпадающему с username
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


# ── /admin ───────────────────────────────────────────────────

@admin_only
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        from db.models.user import User
        from db.models.guild import Guild
        users   = db.query(User).count()
        guilds  = db.query(Guild).count()
        premium = db.query(User).filter(User.is_premium == True).count()
        g_prem  = db.query(Guild).filter(Guild.is_premium == True).count()
    finally:
        db.close()

    text = (
        f"🛡 *Панель управления Anti-Doomer*\n\n"
        f"👥 Пользователей: *{users}*\n"
        f"🏰 Гильдий: *{guilds}*\n"
        f"👑 Premium-пользователей: *{premium}*\n"
        f"🏰 Premium-гильдий: *{g_prem}*\n\n"
        f"*Поиск:* по ID, @имени героя или ответом на сообщение\n\n"
        f"*Команды:*\n"
        f"`/whois` — инфо о пользователе\n"
        f"`/grant_premium` — выдать личный Premium\n"
        f"`/revoke_premium` — забрать Premium\n"
        f"`/grant_guild_premium CHAT_ID дней` — гильдейский Premium\n"
        f"`/grant_title код_титула` — выдать титул\n"
        f"`/grant_card код_карточки` — выдать карточку\n"
        f"`/add_title code Название Описание` — добавить титул\n"
        f"`/add_card code Название` — добавить карточку\n"
        f"`/list_titles` / `/list_cards` — каталоги\n"
        f"`/bot_stats` — статистика\n"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ── Premium ──────────────────────────────────────────────────

@admin_only
async def grant_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = await _resolve_user(update, context, db)
        if not user:
            await update.message.reply_text(
                "❌ Пользователь не найден.\n"
                "Используй: `/grant_premium ID` или ответь на сообщение.",
                parse_mode="Markdown")
            return
        user.is_premium = True
        db.commit()
        hero_name = user.hero_name
        tg_id     = user.telegram_user_id
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ *{hero_name}* получил Personal Premium!", parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=tg_id,
            text=(
                "👑 *Тебе выдан Personal Premium!*\n\n"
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
        user.is_premium = False
        db.commit()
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
