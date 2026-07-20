"""
Управление гильдией — загрузка GIF, статистика, роли, инфо.
Доступно только OWNER и ADMIN (где указано).
"""
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, CallbackQueryHandler, filters,
)
from db.session import get_session
from bot.services import user_service, guild_service
from bot.services.media_service import (
    get_guild_media, add_guild_media,
    delete_guild_media, count_guild_media, MAX_GIFS_PER_TYPE,
)
from bot.locales import get_locale

logger = logging.getLogger(__name__)

# FSM состояния для загрузки GIF
AWAIT_GIF = 50


# ── Вспомогательная функция проверки роли ───────────────────

def _get_user_role(db, user_id: int, guild_id: int) -> str | None:
    membership = user_service.get_membership(db, user_id, guild_id)
    return membership.role if membership else None


# ── /guild_info — карточка гильдии ──────────────────────────

def extract_upload_media(message) -> tuple[str, str] | None:
    """Извлекает file_id и имя файла из любой анимации Telegram.

    Поддерживаются: встроенные GIF/анимации, animation, gif-документы и
    mp4-анимации, приходящие как video.
    """
    animation = getattr(message, "animation", None)
    if animation:
        return animation.file_id, animation.file_name or "animation.gif"

    document = getattr(message, "document", None)
    if document:
        mime_type = (document.mime_type or "").lower()
        file_name = (document.file_name or "").lower()
        if (
            mime_type.startswith("image/gif")
            or mime_type.startswith("video/")
            or file_name.endswith(".gif")
            or file_name.endswith(".mp4")
            or file_name.endswith(".webm")
        ):
            return document.file_id, document.file_name or "animation.gif"
        return None

    video = getattr(message, "video", None)
    if video:
        mime_type = (video.mime_type or "").lower()
        if mime_type.startswith("video/") and ("mp4" in mime_type or "webm" in mime_type):
            return video.file_id, video.file_name or "animation.mp4"

    return None


async def guild_info(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            t0 = get_locale(user.language_code if user else "en")
            await update.message.reply_text(t0.NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        members = guild_service.get_guild_members(db, user.active_guild_id)
        leaders = user_service.get_guild_leaderboard(db, user.active_guild_id)

        owner = next((m for m in members if m.role == "OWNER"), None)
        total_quests = sum(m.user.quests_done for m in members)

        top3 = leaders[:3]
        top3_text = ""
        for i, member in enumerate(top3, 1):
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, "▸")
            top3_text += t.GM_TOP3_ROW.format(
                medal=medal, hero_name=member.hero_name, reputation=member.reputation)
        if not top3_text:
            top3_text = t.GM_TOP3_EMPTY

        premium_line = ""
        if guild.is_premium and guild.premium_until:
            premium_line = t.GM_GUILD_PREMIUM_LINE.format(
                until=guild.premium_until.strftime('%d.%m.%Y'))

        text = t.GM_GUILD_INFO_TEXT.format(
            guild_title=guild.title, premium_line=premium_line,
            owner_name=owner.user.hero_name if owner else "—",
            member_count=len(members), total_quests=total_quests,
            created_at=guild.created_at.strftime('%d.%m.%Y'),
            top3_text=top3_text,
        )
        await update.message.reply_text(text, parse_mode="Markdown")
    finally:
        db.close()


# ── /guild_stats — статистика для OWNER и ADMIN ─────────────

async def guild_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            t0 = get_locale(user.language_code if user else "en")
            await update.message.reply_text(t0.NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        role = _get_user_role(db, user.id, user.active_guild_id)
        if role not in ("OWNER", "ADMIN"):
            await update.message.reply_text(t.GM_STATS_FORBIDDEN)
            return

        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        stats = guild_service.get_guild_stats(db, user.active_guild_id)

        inactive_names = ", ".join(
            m.user.hero_name for m in stats["inactive"][:5]
        ) if stats["inactive"] else t.GM_ALL_ACTIVE

        text = t.GM_STATS_TEXT.format(
            guild_title=guild.title,
            member_count=stats['member_count'],
            completed_week=stats['completed_week'],
            failed_week=stats['failed_week'],
            avg_streak=stats['avg_streak'],
            inactive_names=inactive_names,
        )
        await update.message.reply_text(text, parse_mode="Markdown")
    finally:
        db.close()


# ── /promote и /demote — управление ролями ──────────────────

async def promote_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Повышает участника до ADMIN. Только для OWNER."""
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            t0 = get_locale(user.language_code if user else "en")
            await update.message.reply_text(t0.NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        role = _get_user_role(db, user.id, user.active_guild_id)
        if role != "OWNER":
            await update.message.reply_text(t.GM_ONLY_OWNER_PROMOTE)
            return

        if not context.args:
            await update.message.reply_text(t.GM_PROMOTE_USAGE, parse_mode="Markdown")
            return

        hero_name = " ".join(context.args)
        from db.models.membership import Membership
        from db.models.user import User as UserModel
        target_membership = (
            db.query(Membership)
            .join(UserModel, UserModel.id == Membership.user_id)
            .filter(
                Membership.guild_id == user.active_guild_id,
                UserModel.hero_name == hero_name,
            )
            .first()
        )

        if not target_membership:
            await update.message.reply_text(
                t.GM_HERO_NOT_FOUND_IN_GUILD.format(hero_name=hero_name),
                parse_mode="Markdown")
            return

        if target_membership.role == "OWNER":
            await update.message.reply_text(t.GM_CANNOT_CHANGE_OWNER)
            return

        user_service.set_role(db, target_membership, "ADMIN")
        guild_service.log_event(db, user.active_guild_id, "role_changed",
                                user_id=target_membership.user_id)

        await update.message.reply_text(
            t.GM_PROMOTED.format(hero_name=hero_name), parse_mode="Markdown")
    finally:
        db.close()


async def demote_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Понижает ADMIN до MEMBER. Только для OWNER."""
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            t0 = get_locale(user.language_code if user else "en")
            await update.message.reply_text(t0.NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        role = _get_user_role(db, user.id, user.active_guild_id)
        if role != "OWNER":
            await update.message.reply_text(t.GM_ONLY_OWNER_ROLES)
            return

        if not context.args:
            await update.message.reply_text(t.GM_DEMOTE_USAGE, parse_mode="Markdown")
            return

        hero_name = " ".join(context.args)
        from db.models.membership import Membership
        from db.models.user import User as UserModel
        target_membership = (
            db.query(Membership)
            .join(UserModel, UserModel.id == Membership.user_id)
            .filter(
                Membership.guild_id == user.active_guild_id,
                UserModel.hero_name == hero_name,
            )
            .first()
        )

        if not target_membership:
            await update.message.reply_text(
                t.GM_HERO_NOT_FOUND.format(hero_name=hero_name), parse_mode="Markdown")
            return

        if target_membership.role in ("OWNER", "MEMBER"):
            await update.message.reply_text(t.GM_CANNOT_DEMOTE)
            return

        user_service.set_role(db, target_membership, "MEMBER")
        guild_service.log_event(db, user.active_guild_id, "role_changed",
                                user_id=target_membership.user_id)

        await update.message.reply_text(
            t.GM_DEMOTED.format(hero_name=hero_name), parse_mode="Markdown")
    finally:
        db.close()


# ── /upload_gif — загрузка кастомных GIF ────────────────────

async def upload_gif_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начало загрузки GIF. Использование: /upload_gif success|fail|support"""
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            t0 = get_locale(user.language_code if user else "en")
            await update.message.reply_text(t0.NOT_IN_GUILD, parse_mode="Markdown")
            return ConversationHandler.END
        t = get_locale(user.language_code)

        role = _get_user_role(db, user.id, user.active_guild_id)
        if role not in ("OWNER", "ADMIN"):
            await update.message.reply_text(t.GM_MYGIFS_FORBIDDEN)
            return ConversationHandler.END

        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        if not guild.is_premium:
            await update.message.reply_text(
                t.GM_UPLOAD_PREMIUM_REQUIRED.format(support_btn=t.MENU_SUPPORT),
                parse_mode="Markdown",
            )
            return ConversationHandler.END

        # Определяем тип из аргументов команды
        valid_types = {
            "success": t.GM_UPLOAD_TYPE_SUCCESS,
            "fail":    t.GM_UPLOAD_TYPE_FAIL,
            "support": t.GM_UPLOAD_TYPE_SUPPORT,
        }
        if not context.args or context.args[0] not in valid_types:
            await update.message.reply_text(t.GM_UPLOAD_USAGE, parse_mode="Markdown")
            return ConversationHandler.END

        media_type = context.args[0]
        count = count_guild_media(db, guild.id, media_type)
        label = valid_types[media_type]
        lang  = user.language_code
        active_guild_id = user.active_guild_id
        user_id = user.id
    finally:
        db.close()

    context.user_data["upload_media_type"] = media_type
    context.user_data["upload_guild_id"]   = active_guild_id
    context.user_data["upload_user_id"]    = user_id

    t = get_locale(lang)
    await update.message.reply_text(
        t.GM_UPLOAD_PROMPT.format(label=label, count=count, max=MAX_GIFS_PER_TYPE),
        parse_mode="Markdown",
    )
    return AWAIT_GIF


async def upload_gif_receive(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Получаем анимацию и показываем превью с кнопками подтверждения."""
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t = get_locale(user.language_code if user else "en")
    finally:
        db.close()

    media = extract_upload_media(update.message)
    if not media:
        await update.message.reply_text(t.GM_UPLOAD_NOT_ANIMATION)
        return AWAIT_GIF

    file_id, file_name = media

    context.user_data["upload_file_id"]   = file_id
    context.user_data["upload_file_name"] = file_name

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(t.GM_UPLOAD_BTN_ADD,    callback_data="gif_confirm:yes"),
        InlineKeyboardButton(t.GM_UPLOAD_BTN_CANCEL, callback_data="gif_confirm:no"),
    ]])

    await update.message.reply_animation(
        animation=file_id,
        caption=t.GM_UPLOAD_CONFIRM_CAPTION.format(file_name=file_name),
        parse_mode="Markdown",
        reply_markup=keyboard,
    )
    return AWAIT_GIF


async def upload_gif_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Подтверждение или отмена добавления GIF."""
    query = update.callback_query
    await query.answer()
    action = query.data.split(":")[1]

    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
    finally:
        db.close()

    if action == "no":
        await query.edit_message_caption(t.GM_UPLOAD_CANCELLED)
        return ConversationHandler.END

    db = get_session()
    try:
        result = add_guild_media(
            db=db,
            guild_id=context.user_data["upload_guild_id"],
            media_type=context.user_data["upload_media_type"],
            file_id=context.user_data["upload_file_id"],
            uploaded_by=context.user_data["upload_user_id"],
            file_name=context.user_data["upload_file_name"],
        )
    finally:
        db.close()

    if result is None:
        await query.edit_message_caption(
            t.GM_UPLOAD_LIMIT_REACHED.format(max=MAX_GIFS_PER_TYPE)
        )
    else:
        await query.edit_message_caption(
            t.GM_UPLOAD_ADDED.format(file_name=context.user_data['upload_file_name']),
            parse_mode="Markdown",
        )
    return ConversationHandler.END


# ── /my_gifs — просмотр медиатеки ───────────────────────────

async def my_gifs(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            t0 = get_locale(user.language_code if user else "en")
            await update.message.reply_text(t0.NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        role = _get_user_role(db, user.id, user.active_guild_id)
        if role not in ("OWNER", "ADMIN"):
            await update.message.reply_text(t.GM_MYGIFS_FORBIDDEN)
            return

        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        if not guild.is_premium:
            await update.message.reply_text(t.GM_MYGIFS_PREMIUM_REQUIRED)
            return

        types = {
            "success": t.GM_UPLOAD_TYPE_SUCCESS,
            "fail":    t.GM_UPLOAD_TYPE_FAIL,
            "support": t.GM_UPLOAD_TYPE_SUPPORT,
        }
        text = t.GM_MYGIFS_HEADER.format(guild_title=guild.title)
        for media_type, label in types.items():
            items = get_guild_media(db, guild.id, media_type)
            text += f"{label}: *{len(items)}/{MAX_GIFS_PER_TYPE}*\n"
            for item in items:
                text += f"  — {item.file_name or item.file_id[:20]} `(id:{item.id})`\n"
        text += t.GM_MYGIFS_DELETE_HINT
    finally:
        db.close()

    await update.message.reply_text(text, parse_mode="Markdown")


# ── /delete_gif — удаление GIF ──────────────────────────────

async def delete_gif(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            t0 = get_locale(user.language_code if user else "en")
            await update.message.reply_text(t0.NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        role = _get_user_role(db, user.id, user.active_guild_id)
        if role not in ("OWNER", "ADMIN"):
            await update.message.reply_text(t.GM_DELETE_FORBIDDEN)
            return

        if not context.args or not context.args[0].isdigit():
            await update.message.reply_text(t.GM_DELETE_USAGE, parse_mode="Markdown")
            return

        media_id = int(context.args[0])
        success  = delete_guild_media(db, media_id, user.active_guild_id)

        if success:
            await update.message.reply_text(t.GM_DELETE_DONE)
        else:
            await update.message.reply_text(t.GM_DELETE_NOT_FOUND, parse_mode="Markdown")
    finally:
        db.close()


# ── ConversationHandler для загрузки ────────────────────────

def build_upload_gif_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("upload_gif", upload_gif_start)],
        states={
            AWAIT_GIF: [
                MessageHandler(filters.ANIMATION | filters.VIDEO | filters.Document.ALL, upload_gif_receive),
                CallbackQueryHandler(upload_gif_confirm, pattern=r"^gif_confirm:"),
            ],
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
        per_message=False,
    )
