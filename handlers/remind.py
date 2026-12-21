from datetime import datetime, timedelta, timezone

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select

from config import TIMEZONE_HOURS
from database.db import SessionLocal
from database.models import Reminder
from handlers.common import get_or_create_user

router = Router()


class AddReminder(StatesGroup):
    text = State()
    time = State()


@router.message(Command("cancel"))
async def cmd_cancel(message, state: FSMContext):
    """Отмена диалога в любой момент."""
    if await state.get_state() is not None:
        await state.clear()
        await message.answer("Отменил ✋")
    else:
        await message.answer("А отменять-то нечего 🙂")


@router.message(Command("remind"))
async def cmd_remind(message, state: FSMContext):
    await state.set_state(AddReminder.text)
    await message.answer("Что напомнить? (или /cancel, чтобы передумать)")


@router.message(AddReminder.text)
async def process_text(message, state: FSMContext):
    await state.update_data(text=message.text[:500])
    await state.set_state(AddReminder.time)
    await message.answer("Когда напомнить? Формат: ДД.ММ.ГГГГ ЧЧ:ММ")


@router.message(AddReminder.time)
async def process_time(message, state: FSMContext):
    try:
        trigger_local = datetime.strptime(message.text.strip(), "%d.%m.%Y %H:%M")
    except ValueError:
        await message.answer("Не понял время. Пример: 25.12.2026 09:30")
        return

    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    now_local = now_utc + timedelta(hours=TIMEZONE_HOURS)
    if trigger_local < now_local:
        await message.answer("Это время уже прошло 🙂 Укажи будущее. Пример: 25.12.2026 09:30")
        return

    trigger_utc = (trigger_local - timedelta(hours=TIMEZONE_HOURS)).replace(tzinfo=timezone.utc)

    data = await state.get_data()
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id)
        session.add(Reminder(user_id=user.id, text=data["text"], trigger_time=trigger_utc))
        await session.commit()

    await state.clear()
    await message.answer(f"✅ Напомню {trigger_local.strftime('%d.%m.%Y %H:%M')}")


@router.message(Command("list"))
async def cmd_list(message):
    """Список активных напоминаний в локальном времени пользователя."""
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id)
        result = await session.execute(
            select(Reminder)
            .where(Reminder.user_id == user.id, Reminder.is_done.is_(False))
            .order_by(Reminder.trigger_time)
        )
        rows = result.scalars().all()

    if not rows:
        await message.answer("Активных напоминаний нет 🤷")
        return

    lines = []
    for i, r in enumerate(rows, 1):
        local_time = r.trigger_time.replace(tzinfo=None) + timedelta(hours=TIMEZONE_HOURS)
        lines.append(f"{i}. {local_time.strftime('%d.%m.%Y %H:%M')} — {r.text}")
    await message.answer("⏰ Активные напоминания:\n" + "\n".join(lines))


@router.message(Command("del"))
async def cmd_del(message):
    """Удалить напоминание по номеру из /list: /del 2"""
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Формат: /del <номер из /list>. Например: /del 2")
        return
    index = int(parts[1])

    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id)
        result = await session.execute(
            select(Reminder)
            .where(Reminder.user_id == user.id, Reminder.is_done.is_(False))
            .order_by(Reminder.trigger_time)
        )
        rows = result.scalars().all()

        if not 1 <= index <= len(rows):
            await message.answer(f"Нет напоминания с номером {index}. Глянь /list")
            return

        removed = rows[index - 1]
        await session.delete(removed)
        await session.commit()

    await message.answer(f"🗑 Убрал: «{removed.text}»")
