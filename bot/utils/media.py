import random
from pathlib import Path
from sqlalchemy.orm import Session

BASE_DIR    = Path(__file__).resolve().parent.parent.parent
SUCCESS_DIR = BASE_DIR / "media" / "success_gifs"
FAIL_DIR    = BASE_DIR / "media" / "fail_gifs"
SUPPORT_DIR = BASE_DIR / "media" / "support_gifs"


def _random_local_gif(folder: Path) -> Path | None:
    gifs = list(folder.glob("*.gif"))
    return random.choice(gifs) if gifs else None


def get_success_gif() -> Path | None:
    return _random_local_gif(SUCCESS_DIR)

def get_fail_gif() -> Path | None:
    return _random_local_gif(FAIL_DIR)

def get_support_gif() -> Path | None:
    return _random_local_gif(SUPPORT_DIR)


async def send_guild_gif(bot, chat_id: int, media_type: str,
                         guild_id: int | None = None) -> None:
    """
    Отправляет GIF в чат.
    Если у гильдии есть кастомные GIF — использует их.
    Иначе fallback на локальные файлы.
    """
    # Пробуем кастомные GIF гильдии
    if guild_id:
        try:
            from db.session import get_session
            from bot.services.media_service import get_random_guild_gif
            db = get_session()
            try:
                file_id = get_random_guild_gif(db, guild_id, media_type)
            finally:
                db.close()

            if file_id:
                await bot.send_animation(chat_id=chat_id, animation=file_id)
                return
        except Exception:
            pass

    # Fallback — локальные GIF из папки
    folder_map = {
        "success": SUCCESS_DIR,
        "fail":    FAIL_DIR,
        "support": SUPPORT_DIR,
    }
    folder = folder_map.get(media_type)
    if folder:
        gif_path = _random_local_gif(folder)
        if gif_path:
            with open(gif_path, "rb") as f:
                await bot.send_animation(chat_id=chat_id, animation=f)
