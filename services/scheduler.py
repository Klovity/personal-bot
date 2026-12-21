import asyncio
import logging
from datetime import datetime, timezone

from sqlalchemy import select

from database.db import SessionLocal
from database.models import Reminder, User

logger = logging.getLogger("scheduler")


async def send_due_reminders(bot):
    """Разово рассылает все напоминания, срок которых уже наступил."""
    now = datetime.now(timezone.utc)
    async with SessionLocal() as session:
        result = await session.execute(
            select(Reminder, User.tg_id)
            .join(User, Reminder.user_id == User.id)
            .where(Reminder.is_done.is_(False), Reminder.trigger_time <= now)
        )
        rows = result.all()

    for reminder, tg_id in rows:
        try:
            await bot.send_message(tg_id, f"⏰ Напоминание: {reminder.text}")
        except Exception as e:
            logger.warning(f"Не доставлено напоминание {reminder.id}: {e}")
            continue
        async with SessionLocal() as session:
            reminder_db = await session.get(Reminder, reminder.id)
            reminder_db.is_done = True
            await session.commit()


async def run_scheduler(bot):
    """Фоновый цикл: проверяет базу раз в 20 секунд."""
    while True:
        try:
            await send_due_reminders(bot)
        except Exception as e:
            logger.error(f"Scheduler error: {e}")
        await asyncio.sleep(20)
