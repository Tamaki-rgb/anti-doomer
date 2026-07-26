from app.bot.locales import get_locale


async def send_onboarding(bot, telegram_user_id: int, hero_name: str, language_code: str = "ru") -> None:
    t = get_locale(language_code)
    await bot.send_message(chat_id=telegram_user_id, text=t.ONBOARDING_STEP1.format(hero_name=hero_name), parse_mode="Markdown")
    await bot.send_message(chat_id=telegram_user_id, text=t.ONBOARDING_STEP2, parse_mode="Markdown")
    await bot.send_message(chat_id=telegram_user_id, text=t.ONBOARDING_STEP3, parse_mode="Markdown")


def mark_onboarding_done(db, user) -> None:
    """Без db.commit() — коммитит session_scope() вызывающей стороны."""
    user.onboarding_done = True
