import random
from pathlib import Path
from sqlalchemy.orm import Session

BASE_DIR    = Path(__file__).resolve().parent.parent.parent
SUCCESS_DIR = BASE_DIR / "media" / "success_gifs"
FAIL_DIR    = BASE_DIR / "media" / "fail_gifs"
SUPPORT_DIR = BASE_DIR / "media" / "support_gifs"

def _random_local(folder):
    gifs = list(folder.glob("*.gif"))
    return random.choice(gifs) if gifs else None

def get_success_gif(): return _random_local(SUCCESS_DIR)
def get_fail_gif():    return _random_local(FAIL_DIR)
def get_support_gif(): return _random_local(SUPPORT_DIR)

async def send_guild_gif(bot, chat_id, media_type, guild_id=None):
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
    folder = {"success": SUCCESS_DIR, "fail": FAIL_DIR, "support": SUPPORT_DIR}.get(media_type)
    if folder:
        p = _random_local(folder)
        if p:
            with open(p, "rb") as f:
                await bot.send_animation(chat_id=chat_id, animation=f)
