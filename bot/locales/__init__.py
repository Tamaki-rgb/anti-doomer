"""
Роутер локализации.
Использование: from bot.locales import get_locale
locale = get_locale(user.language_code)
locale.WELCOME_PRIVATE
"""
from bot.locales import ru, en, tr

_LOCALES = {
    "ru": ru,
    "en": en,
    "tr": tr,
}

def get_locale(language_code: str):
    return _LOCALES.get(language_code, ru)
