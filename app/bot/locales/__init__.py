"""
Диспетчер локалей: выбор модуля по языку + проверка полноты ключей.

`check_locale_completeness()` — то, чего не было в оригинале: на старте
бота (см. app/bot/main.py) сверяет набор атрибутов всех 5 локалей с эталоном
(`en`) и логирует расхождения. На момент пересборки расхождений не было
(проверено вручную: все 5 файлов содержат одинаковые 275 ключей), но при
дальнейшем росте контента (питомцы, снаряжение, сезонки — новые тексты x5
языков) риск разойтись реален, и раньше это привело бы к `AttributeError`
в рантайме на конкретном языке вместо явной ошибки при старте.
"""
from __future__ import annotations

import logging
import re

from app.bot.locales import en, es, kk, ru, tr

logger = logging.getLogger(__name__)

_LOCALES = {"ru": ru, "en": en, "tr": tr, "kk": kk, "es": es}


def get_locale(language_code: str):
    """Fallback — английский (а не русский), чтобы не показывать русский текст пользователям с незнакомым языком."""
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


def _public_attrs(module) -> set[str]:
    return {name for name in dir(module) if not name.startswith("_")}


def check_locale_completeness(canonical: str = "en") -> dict[str, list[str]]:
    """
    Сверяет ключи всех локалей с канонической (по умолчанию en). Возвращает
    {"lang_code": [отсутствующие_ключи]} только для языков, где есть расхождение.
    Логирует найденные расхождения через logger.warning — вызывать при старте бота.
    """
    canonical_module = _LOCALES[canonical]
    canonical_keys = _public_attrs(canonical_module)

    missing: dict[str, list[str]] = {}
    for code, module in _LOCALES.items():
        if code == canonical:
            continue
        module_keys = _public_attrs(module)
        gap = sorted(canonical_keys - module_keys)
        if gap:
            missing[code] = gap
            logger.warning(
                "Локаль '%s' отстаёт от эталона '%s' на %d ключей: %s",
                code, canonical, len(gap), gap,
            )
    return missing
