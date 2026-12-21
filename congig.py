import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("TOKEN", "")
# Локально и в тестах — SQLite, на Render можно подставить Postgres через переменную окружения
DB_URL: str = os.getenv("DB_URL", "sqlite+aiosqlite:///./personal_bot.db")
# Сдвиг локального времени относительно UTC (например, 7 для UTC+7)
TIMEZONE_HOURS: int = int(os.getenv("TIMEZONE_HOURS", "0"))
