import os
from dotenv import load_dotenv
load_dotenv()
BOT_TOKEN: str = os.environ["BOT_TOKEN"]
DATABASE_URL: str = os.environ["DATABASE_URL"]
ADMIN_USER_ID: int = int(os.environ.get("ADMIN_USER_ID", "1881831002"))

# Таймзона для cron-задач планировщика (напоминания, отчёты и т.д.).
# ВАЖНО: раньше таймзона бралась из системной таймзоны ОС в момент старта
# (datetime.now().astimezone().tzinfo). Внутри Docker-контейнера системная
# таймзона почти всегда UTC, из-за чего задача "9 утра" реально срабатывала
# в 9:00 UTC = 14:00 по Алматы (UTC+5). Теперь таймзона задаётся явно,
# не зависит от ОС и настраивается через .env / переменные окружения.
TIMEZONE: str = os.environ.get("TIMEZONE", "Asia/Almaty")
