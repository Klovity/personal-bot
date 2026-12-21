import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("TOKEN", "")
# Локально и в тестах — SQLite, на Render подставим Postgres через переменную окружения
DB_URL: str = os.getenv("DB_URL", "sqlite+aiosqlite:///./personal_bot.db")
# Прокси нужен только локально, если Telegram API недоступен напрямую
PROXY_URL: str | None = os.getenv("PROXY_URL") or None
