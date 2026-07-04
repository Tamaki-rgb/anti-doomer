from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from db.session import get_session
from bot.services import guild_service, user_service
from bot.locales import get_locale
from bot.locales import ru as default_t


async def on_bot_added_to_group(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    new_members = update.message.new_chat_members or []
    if not any(m.id == context.bot.id for m in new_members):
        return
    await _register_guild(update, context)


async def register_guild_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat.type == "private":
        await update.message.reply_text("Эту команду нужно написать в группе.")
        return
    await _register_guild(update, context)


async def _register_guild(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    db = get_session()
    try:
        existing = guild_service.get_guild_by_chat_id(db, chat.id)
        if existing:
            await update.message.reply_text(
                default_t.GUILD_ALREADY_EXISTS.format(title=existing.title),
                parse_mode="Markdown",
            )
            return
        title = chat.title or f"Guild {chat.id}"
        guild_service.create_guild(db, chat.id, title)
    finally:
        db.close()

    bot_username = (await context.bot.get_me()).username
    await context.bot.send_message(
        chat_id=chat.id,
        text=default_t.GROUP_WELCOME_BOT.format(bot_username=bot_username),
        parse_mode="Markdown",
    )
