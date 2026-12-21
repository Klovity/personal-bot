import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, PROXY_URL
from database.db import init_db
from handlers import common, mood, remind, secret, week


async def main():
    logging.basicConfig(level=logging.INFO)
    await init_db()

    # Если задан прокси — бот ходит в Telegram через него, иначе напрямую
    session = AiohttpSession(proxy=PROXY_URL) if PROXY_URL else None
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_routers(common.router, week.router, mood.router, remind.router, secret.router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
