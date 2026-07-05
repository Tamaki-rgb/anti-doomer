import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str    = os.environ["BOT_TOKEN"]
DATABASE_URL: str = os.environ["DATABASE_URL"]
ADMIN_USER_ID: int = int(os.environ.get("ADMIN_USER_ID", "1881831002"))

# Часовой пояс для дедлайнов — UTC+5 (Казахстан)
# Меняй если нужен другой: "Europe/Moscow" = UTC+3, "Asia/Almaty" = UTC+5
TIMEZONE: str = os.environ.get("TIMEZONE", "Asia/Almaty")
