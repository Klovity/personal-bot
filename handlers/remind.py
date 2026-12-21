from datetime import datetime

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.db import SessionLocal
from database.models import Reminder
from handlers.common import get_or_create_user

router = Router()


class AddReminder(StatesGroup):
    text = State()
    time = State()


@router.message(Command("remind"))
async def cmd_remind(message, state: FSMContext):
    await state.set_state(AddReminder.text)
    await message.answer("Что напомнить?")


@router.message(AddReminder.text)
async def process_text(message, state: FSMContext):
    await state.update_data(text=message.text[:500])
    await state.set_state(AddReminder.time)
    await message.answer("Когда напомнить? Формат: ДД.ММ.ГГГГ ЧЧ:ММ")


@router.message(AddReminder.time)
async def process_time(message, state: FSMContext):
    try:
        trigger = datetime.strptime(message.text.strip(), "%d.%m.%Y %H:%M")
    except ValueError:
        await message.answer("Не понял время. Пример: 25.12.2026 09:30")
        return

    data = await state.get_data()
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id)
        session.add(Reminder(user_id=user.id, text=data["text"], trigger_time=trigger))
        await session.commit()

    await state.clear()
    await message.answer("✅ Напоминание сохранено")
