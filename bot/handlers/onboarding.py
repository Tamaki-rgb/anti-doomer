from telegram import Update
from telegram.ext import ContextTypes
from db.session import get_session
from bot.services import user_service
from bot.locales import get_locale


async def send_onboarding(bot, telegram_user_id: int, hero_name: str, language_code: str = "ru") -> None:
    """Отправляет три шага онбординга после вступления в гильдию."""
    t = get_locale(language_code)
    await bot.send_message(
        chat_id=telegram_user_id,
        text=t.ONBOARDING_STEP1.format(hero_name=hero_name),
        parse_mode="Markdown",
    )
    await bot.send_message(
        chat_id=telegram_user_id,
        text=t.ONBOARDING_STEP2,
        parse_mode="Markdown",
    )
    await bot.send_message(
        chat_id=telegram_user_id,
        text=t.ONBOARDING_STEP3,
        parse_mode="Markdown",
    )


async def mark_onboarding_done(db, user) -> None:
    user.onboarding_done = 1
    db.commit()
