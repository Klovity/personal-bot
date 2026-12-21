from aiogram import Router
from aiogram.filters import Command

from database.db import SessionLocal
from services.summary import week_summary

router = Router()


@router.message(Command("week"))
async def cmd_week(message):
    async with SessionLocal() as session:
        data = await week_summary(session, message.from_user.id)
    await message.answer(
        "📊 Сводка за 7 дней:\n"
        f"Настроений записано: {data['moods']}\n"
        f"Напоминаний выполнено: {data['reminders_done']}\n"
        f"В ожидании: {data['reminders_pending']}"
    )
