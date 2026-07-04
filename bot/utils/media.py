import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SUCCESS_DIR = BASE_DIR / "media" / "success_gifs"
FAIL_DIR    = BASE_DIR / "media" / "fail_gifs"
SUPPORT_DIR = BASE_DIR / "media" / "support_gifs"


def _random_gif(folder: Path) -> Path | None:
    gifs = list(folder.glob("*.gif"))
    return random.choice(gifs) if gifs else None


def get_success_gif() -> Path | None:
    return _random_gif(SUCCESS_DIR)

def get_fail_gif() -> Path | None:
    return _random_gif(FAIL_DIR)

def get_support_gif() -> Path | None:
    return _random_gif(SUPPORT_DIR)
