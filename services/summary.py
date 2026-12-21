from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Mood, Reminder, User


async def week_summary(session: AsyncSession, tg_id: int) -> dict:
    week_ago = datetime.utcnow() - timedelta(days=7)
    user = await session.scalar(select(User).where(User.tg_id == tg_id))
    if user is None:
        return {"moods": 0, "reminders_done": 0, "reminders_pending": 0}

    moods = await session.scalar(
        select(func.count(Mood.id)).where(Mood.user_id == user.id, Mood.timestamp >= week_ago)
    )
    done = await session.scalar(
        select(func.count(Reminder.id)).where(
            Reminder.user_id == user.id, Reminder.is_done.is_(True), Reminder.trigger_time >= week_ago
        )
    )
    pending = await session.scalar(
        select(func.count(Reminder.id)).where(Reminder.user_id == user.id, Reminder.is_done.is_(False))
    )
    return {"moods": moods, "reminders_done": done, "reminders_pending": pending}
