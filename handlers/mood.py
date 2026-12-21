from aiogram import Router
from aiogram.filters import Command, CommandObject

from database.db import SessionLocal
from database.models import Mood
from handlers.common import get_or_create_user

router = Router()


@router.message(Command("mood"))
async def cmd_mood(message, command: CommandObject):
    args = (command.args or "").strip()
    if not args.lstrip("-").isdigit() or not 1 <= int(args) <= 10:
        await message.answer("Укажи оценку от 1 до 10: /mood 7")
        return
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id)
        session.add(Mood(user_id=user.id, value=int(args)))
        await session.commit()
    await message.answer(f"Настроение {args}/10 записано ✅")
