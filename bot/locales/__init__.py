from bot.locales import ru, en, tr, kk, es
import re

_LOCALES = {"ru": ru, "en": en, "tr": tr, "kk": kk, "es": es}

def get_locale(language_code: str):
    # Fallback — английский (а не русский), чтобы не показывать
    # русский текст пользователям с незнакомым/неподдерживаемым языком.
    return _LOCALES.get(language_code, en)


def menu_regex(attr_name: str) -> str:
    """
    Строит regex вида "^(вариант_ru|вариант_en|вариант_es|...)$" из значения
    атрибута attr_name во ВСЕХ локалях. Нужно для ReplyKeyboardMarkup-кнопок:
    они не поддерживают callback_data, а просто шлют текст кнопки сообщением,
    поэтому MessageHandler должен узнавать кнопку независимо от того, на
    каком языке она была подписана у конкретного пользователя.
    """
    variants = []
    seen = set()
    for locale in _LOCALES.values():
        value = getattr(locale, attr_name, None)
        if value and value not in seen:
            seen.add(value)
            variants.append(re.escape(value))
    return "^(" + "|".join(variants) + ")$"
