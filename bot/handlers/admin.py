"""
Админ-панель Anti-Doomer.
Доступна только пользователю с ADMIN_USER_ID из .env
Поиск пользователей по Telegram ID.
"""
import os
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler, MessageHandler, filters, ConversationHandler
from db.session import get_session
from bot.services import user_service, guild_service
from bot.services.title_service import (
    grant_title, grant_card, add_title_to_catalog,
    add_card_to_catalog, get_title_catalog, get_card_catalog,
    get_title_info, get_card_info,
)

ADMIN_USER_ID = int(os.environ.get("ADMIN_USER_ID", "1881831002"))
AWAIT_CARD_IMAGE = 60


def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_USER_ID


def admin_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not is_admin(update.effective_user.id):
            return
        return await func(update, context)
    return wrapper


# ── /myid — узнать свой Telegram ID ─────────────────────────

async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Любой пользователь может узнать свой Telegram ID."""
    user_id = update.effective_user.id
    await update.message.reply_text(
        f"🆔 *Твой Telegram ID:*\n\n`{user_id}`\n\n"
        f"Отправь это число администратору для получения наград.",
        parse_mode="Markdown",
    )


# ── /admin — главная панель ──────────────────────────────────

@admin_only
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        from db.models.user import User
        from db.models.guild import Guild
        user_count     = db.query(User).count()
        guild_count    = db.query(Guild).count()
        premium_users  = db.query(User).filter(User.is_premium == True).count()
        premium_guilds = db.query(Guild).filter(Guild.is_premium == True).count()
    finally:
        db.close()

    text = (
        f"🛡 *Панель управления Anti-Doomer*\n\n"
        f"👥 Пользователей: *{user_count}*\n"
        f"🏰 Гильдий: *{guild_count}*\n"
        f"👑 Premium-пользователей: *{premium_users}*\n"
        f"🏰 Premium-гильдий: *{premium_guilds}*\n\n"
        f"*Все команды используют Telegram ID пользователя.*\n"
        f"Пользователь узнаёт свой ID командой /myid\n\n"
        f"*Команды:*\n"
        f"`/grant_premium TG_ID` — выдать личный Premium\n"
        f"`/revoke_premium TG_ID` — забрать Premium\n"
        f"`/grant_guild_premium CHAT_ID дней` — выдать гильдейский Premium\n"
        f"`/grant_title TG_ID code` — выдать титул\n"
        f"`/grant_card TG_ID code` — выдать карточку\n"
        f"`/add_title code Название Описание` — добавить титул\n"
        f"`/add_card code Название` — добавить карточку (потом пришли фото)\n"
        f"`/list_titles` — список титулов\n"
        f"`/list_cards` — список карточек\n"
        f"`/whois TG_ID` — найти пользователя по ID\n"
        f"`/bot_stats` — статистика\n"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ── /whois — найти пользователя по Telegram ID ───────────────

@admin_only
async def whois(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(
            "Использование: `/whois TG_ID`", parse_mode="Markdown")
        return

    tg_id = int(context.args[0])
    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        if not user:
            await update.message.reply_text(f"❌ Пользователь с ID `{tg_id}` не найден.",
                                            parse_mode="Markdown")
            return
        premium_str = "👑 Да" if user.is_premium else "Нет"
        guild_name  = user.active_guild.title if user.active_guild else "—"
        text = (
            f"👤 *Пользователь найден:*\n\n"
            f"🗡 Герой: *{user.hero_name}*\n"
            f"🆔 TG ID: `{user.telegram_user_id}`\n"
            f"🏰 Гильдия: {guild_name}\n"
            f"📊 Репутация: {user.reputation}\n"
            f"✅ Квестов: {user.quests_done}\n"
            f"👑 Premium: {premium_str}\n"
        )
    finally:
        db.close()

    await update.message.reply_text(text, parse_mode="Markdown")


# ── Premium ──────────────────────────────────────────────────

@admin_only
async def grant_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(
            "Использование: `/grant_premium TG_ID`\n\n"
            "Пользователь узнаёт свой ID командой /myid",
            parse_mode="Markdown")
        return

    tg_id = int(context.args[0])
    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        if not user:
            await update.message.reply_text(f"❌ Пользователь `{tg_id}` не найден.",
                                            parse_mode="Markdown")
            return
        user.is_premium = True
        db.commit()
        hero_name = user.hero_name
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ *{hero_name}* (`{tg_id}`) получил личный Premium!",
        parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=tg_id,
            text=(
                "👑 *Тебе выдан личный Premium!*\n\n"
                "Ты теперь *Покровитель Авантюристов*.\n"
                "Значок 👑 появился рядом с твоим именем.\n\n"
                "Настрой кастомный emoji: `/set_emoji`\n"
                "Добавь личную заметку: `/set_note Твой девиз`"
            ),
            parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def revoke_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(
            "Использование: `/revoke_premium TG_ID`", parse_mode="Markdown")
        return

    tg_id = int(context.args[0])
    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        if not user:
            await update.message.reply_text(f"❌ Пользователь `{tg_id}` не найден.",
                                            parse_mode="Markdown")
            return
        user.is_premium = False
        db.commit()
        hero_name = user.hero_name
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ Premium у *{hero_name}* (`{tg_id}`) забран.",
        parse_mode="Markdown")


@admin_only
async def grant_guild_premium_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Использование: `/grant_guild_premium CHAT_ID дней`\n"
            "Например: `/grant_guild_premium -1001234567890 30`",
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
            await update.message.reply_text(f"❌ Гильдия с chat_id `{chat_id}` не найдена.",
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
async def grant_title_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2 or not context.args[0].isdigit():
        await update.message.reply_text(
            "Использование: `/grant_title TG_ID code_титула`\n\n"
            "Например: `/grant_title 123456789 fire_legend`",
            parse_mode="Markdown")
        return

    tg_id      = int(context.args[0])
    title_code = context.args[1]

    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        if not user:
            await update.message.reply_text(f"❌ Пользователь `{tg_id}` не найден.",
                                            parse_mode="Markdown")
            return
        title_info = get_title_info(db, title_code)
        if not title_info:
            await update.message.reply_text(
                f"❌ Титул `{title_code}` не найден в каталоге.\n"
                f"Сначала добавь: `/add_title {title_code} Название`",
                parse_mode="Markdown")
            return
        result     = grant_title(db, user.id, title_code)
        hero_name  = user.hero_name
        title_name = title_info.name
    finally:
        db.close()

    if result is None:
        await update.message.reply_text(
            f"⚠️ У *{hero_name}* уже есть титул `{title_code}`.",
            parse_mode="Markdown")
        return

    await update.message.reply_text(
        f"✅ *{hero_name}* (`{tg_id}`) получил титул «{title_name}»!",
        parse_mode="Markdown")
    try:
        await context.bot.send_message(
            chat_id=tg_id,
            text=(
                f"🎖 *Новый титул!*\n\n"
                f"Тебе выдан титул *«{title_name}»*!\n\n"
                f"Выбери его активным: `/my_titles`"
            ),
            parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def add_title_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.message.reply_text(
            "Использование: `/add_title code Название Описание`\n\n"
            "Например: `/add_title fire_legend Легенда Огня Выдаётся победителям ивента`",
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
        f"✅ Титул `{code}` — *{name}* добавлен в каталог!",
        parse_mode="Markdown")


@admin_only
async def list_titles_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
async def grant_card_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2 or not context.args[0].isdigit():
        await update.message.reply_text(
            "Использование: `/grant_card TG_ID code_карточки`\n\n"
            "Например: `/grant_card 123456789 summer_card`",
            parse_mode="Markdown")
        return

    tg_id     = int(context.args[0])
    card_code = context.args[1]

    db = get_session()
    try:
        from db.models.user import User
        user = db.query(User).filter(User.telegram_user_id == tg_id).first()
        if not user:
            await update.message.reply_text(f"❌ Пользователь `{tg_id}` не найден.",
                                            parse_mode="Markdown")
            return
        card_info = get_card_info(db, card_code)
        if not card_info:
            await update.message.reply_text(
                f"❌ Карточка `{card_code}` не найдена в каталоге.",
                parse_mode="Markdown")
            return
        result    = grant_card(db, user.id, card_code)
        hero_name = user.hero_name
        card_name = card_info.name
        card_img  = card_info.image_file_id
    finally:
        db.close()

    if result is None:
        await update.message.reply_text(
            f"⚠️ У *{hero_name}* уже есть карточка `{card_code}`.",
            parse_mode="Markdown")
        return

    await update.message.reply_text(
        f"✅ *{hero_name}* (`{tg_id}`) получил карточку «{card_name}»!",
        parse_mode="Markdown")
    try:
        await context.bot.send_photo(
            chat_id=tg_id,
            photo=card_img,
            caption=(
                f"🎴 *Новая карточка!*\n\n"
                f"Тебе выдана карточка *«{card_name}»*!\n\n"
                f"Выбери её активной: `/my_cards`"
            ),
            parse_mode="Markdown",
        )
    except Exception:
        pass


@admin_only
async def add_card_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if len(context.args) < 2:
        await update.message.reply_text(
            "Использование: `/add_card code Название`\n\n"
            "Например: `/add_card summer_card Карточка Лета`\n"
            "После команды пришли картинку.",
            parse_mode="Markdown")
        return ConversationHandler.END

    context.user_data["new_card_code"] = context.args[0]
    context.user_data["new_card_name"] = " ".join(context.args[1:])
    await update.message.reply_text(
        f"📸 Теперь пришли картинку для карточки `{context.args[0]}`.",
        parse_mode="Markdown")
    return AWAIT_CARD_IMAGE


async def got_card_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END
    if not update.message.photo:
        await update.message.reply_text("❌ Нужна картинка (фото). Попробуй ещё раз.")
        return AWAIT_CARD_IMAGE

    file_id = update.message.photo[-1].file_id
    code    = context.user_data.get("new_card_code")
    name    = context.user_data.get("new_card_name")

    db = get_session()
    try:
        add_card_to_catalog(db, code, name, file_id)
    finally:
        db.close()

    await update.message.reply_text(
        f"✅ Карточка `{code}` — *{name}* добавлена в каталог!",
        parse_mode="Markdown")
    return ConversationHandler.END


@admin_only
async def list_cards_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
async def bot_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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

    await update.message.reply_text(
        f"📊 *Статистика Anti-Doomer*\n\n"
        f"👥 Пользователей: *{users}*\n"
        f"🏰 Гильдий: *{guilds}*\n"
        f"📜 Всего квестов: *{quests}*\n"
        f"✅ Завершено: *{done}*\n"
        f"❌ Провалено: *{failed}*\n"
        f"👑 Premium-пользователей: *{premium}*",
        parse_mode="Markdown",
    )


def build_add_card_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("add_card", add_card_cmd)],
        states={
            AWAIT_CARD_IMAGE: [MessageHandler(filters.PHOTO, got_card_image)],
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
        per_message=False,
    )
