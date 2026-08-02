"""
Отправка GIF-анимаций в Telegram: сперва кастомная медиатека гильдии,
если своих нет — локальные файлы из media/*_gifs.

Отличие от оригинала (`bot/utils/media.py`): функция `send_guild_gif`
принимает уже открытую сессию `db` параметром, а не открывает свою
(`get_session()`) внутри `try/except Exception: pass`, которая тихо
глотала любую ошибку БД. Если вызывающий хендлер не в контексте
`session_scope()` — значит гифка гильдии в этот момент недоступна и нужно
явно передать `db=None`, а не полагаться на скрытый fallback через except.
"""
from __future__ import annotations

import random
from pathlib import Path

from sqlalchemy.orm import Session
from telegram import Bot

from app.services import guild_service, media_service

BASE_DIR = Path(__file__).resolve().parent.parent.parent
LOCAL_MEDIA_DIRS = {
    "success": BASE_DIR / "media" / "success_gifs",
    "fail": BASE_DIR / "media" / "fail_gifs",
    "support": BASE_DIR / "media" / "support_gifs",
}


def _random_local_gif(media_type: str) -> Path | None:
    folder = LOCAL_MEDIA_DIRS.get(media_type)
    if not folder or not folder.exists():
        return None
    gifs = list(folder.glob("*.gif"))
    return random.choice(gifs) if gifs else None


async def send_guild_gif(
    bot: Bot, chat_id: int, media_type: str,
    db: Session | None = None, guild_id: int | None = None,
) -> None:
    """
    НАЙДЕННЫЙ БАГ: раньше кастомные GIF гильдии были доступны навсегда, как
    только гильдия хоть раз их загрузила — загрузка проверяла Premium (см.
    guild_manage.py), а вот ОТПРАВКА — нет. Из-за этого после истечения
    Premium гильдия продолжала пользоваться своими гифками бесплатно.
    Теперь статус Premium проверяется на каждой отправке. GuildMedia-записи
    при этом НИГДЕ не удаляются — если Premium купят заново, старые гифки
    станут доступны автоматически, без ручного восстановления.
    """
    if db is not None and guild_id is not None:
        guild = guild_service.get_guild_by_id(db, guild_id)
        if guild and guild_service.is_guild_premium_active(guild):
            file_id = media_service.get_random_guild_gif(db, guild_id, media_type)
            if file_id:
                await bot.send_animation(chat_id=chat_id, animation=file_id)
                return

    local_path = _random_local_gif(media_type)
    if local_path:
        with open(local_path, "rb") as f:
            await bot.send_animation(chat_id=chat_id, animation=f)
