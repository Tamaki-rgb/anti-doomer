"""
Сервис кастомной медиатеки гильдии (GIF на success/fail/support).

Отличие от оригинала: без `db.commit()`/`db.refresh()` внутри (см. общий
комментарий в user_service.py) и без прямого `import random` пополам с
бизнес-логикой — выбор случайного файла оставлен здесь как единственная
чисто "рандомная" операция без сайд-эффектов, а отправка в Telegram и
фолбэк на локальные файлы вынесены в `app/bot/media.py` (там уже нужен
`Bot`-объект, не место для db-сервиса).
"""
from __future__ import annotations

import random

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.guild_media import GuildMedia
from app.domain import balance


def get_guild_media(db: Session, guild_id: int, media_type: str) -> list[GuildMedia]:
    return list(
        db.scalars(
            select(GuildMedia)
            .where(GuildMedia.guild_id == guild_id, GuildMedia.media_type == str(media_type))
            .order_by(GuildMedia.created_at.desc())
        )
    )


def count_guild_media(db: Session, guild_id: int, media_type: str) -> int:
    return db.scalar(
        select(func.count()).select_from(GuildMedia).where(
            GuildMedia.guild_id == guild_id, GuildMedia.media_type == str(media_type),
        )
    ) or 0


def add_guild_media(
    db: Session, guild_id: int, media_type: str, file_id: str,
    uploaded_by: int, file_name: str | None = None,
) -> GuildMedia | None:
    """Добавляет GIF. Возвращает None, если лимит (balance.MAX_GUILD_MEDIA_PER_TYPE) достигнут."""
    if count_guild_media(db, guild_id, media_type) >= balance.MAX_GUILD_MEDIA_PER_TYPE:
        return None
    media = GuildMedia(
        guild_id=guild_id, media_type=str(media_type), file_id=file_id,
        file_name=file_name, uploaded_by=uploaded_by,
    )
    db.add(media)
    db.flush()
    return media


def delete_guild_media(db: Session, media_id: int, guild_id: int) -> bool:
    media = db.scalar(
        select(GuildMedia).where(GuildMedia.id == media_id, GuildMedia.guild_id == guild_id)
    )
    if not media:
        return False
    db.delete(media)
    return True


def get_random_guild_gif(db: Session, guild_id: int, media_type: str) -> str | None:
    """file_id случайного кастомного GIF гильдии этого типа, или None если своих нет."""
    items = get_guild_media(db, guild_id, media_type)
    if not items:
        return None
    return random.choice(items).file_id
