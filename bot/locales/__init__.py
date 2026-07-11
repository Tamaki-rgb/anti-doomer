from bot.locales import ru, en, tr, kk, es

_LOCALES = {"ru": ru, "en": en, "tr": tr, "kk": kk, "es": es}

def get_locale(language_code: str):
    return _LOCALES.get(language_code, ru)
