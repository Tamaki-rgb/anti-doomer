from sqlalchemy.orm import Session
from db.models.guild_media import GuildMedia

MAX_GIFS_PER_TYPE = 10  # Лимит для Premium гильдий


def get_guild_media(db: Session, guild_id: int, media_type: str) -> list[GuildMedia]:
    return (
        db.query(GuildMedia)
        .filter(GuildMedia.guild_id == guild_id, GuildMedia.media_type == media_type)
        .order_by(GuildMedia.created_at.desc())
        .all()
    )


def count_guild_media(db: Session, guild_id: int, media_type: str) -> int:
    return (
        db.query(GuildMedia)
        .filter(GuildMedia.guild_id == guild_id, GuildMedia.media_type == media_type)
        .count()
    )


def add_guild_media(
    db: Session,
    guild_id: int,
    media_type: str,
    file_id: str,
    uploaded_by: int,
    file_name: str | None = None,
) -> GuildMedia | None:
    """Добавляет GIF. Возвращает None если лимит достигнут."""
    if count_guild_media(db, guild_id, media_type) >= MAX_GIFS_PER_TYPE:
        return None
    media = GuildMedia(
        guild_id=guild_id,
        media_type=media_type,
        file_id=file_id,
        file_name=file_name,
        uploaded_by=uploaded_by,
    )
    db.add(media)
    db.commit()
    db.refresh(media)
    return media


def delete_guild_media(db: Session, media_id: int, guild_id: int) -> bool:
    media = db.query(GuildMedia).filter(
        GuildMedia.id == media_id,
        GuildMedia.guild_id == guild_id,
    ).first()
    if not media:
        return False
    db.delete(media)
    db.commit()
    return True


def get_random_guild_gif(db: Session, guild_id: int, media_type: str) -> str | None:
    """Возвращает случайный file_id из медиатеки гильдии или None."""
    import random
    items = get_guild_media(db, guild_id, media_type)
    if not items:
        return None
    return random.choice(items).file_id
