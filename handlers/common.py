from aiogram import Router
from aiogram.filters import Command, CommandStart
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import SessionLocal
from database.models import User

router = Router()


async def get_or_create_user(session: AsyncSession, tg_id: int) -> User:
    """Находит пользователя по tg_id или создаёт нового."""
    user = await session.scalar(select(User).where(User.tg_id == tg_id))
    if user is None:
        user = User(tg_id=tg_id)
        session.add(user)
        await session.commit()
        await session.refresh(user)
    return user


@router.message(CommandStart())
async def cmd_start(message):
    async with SessionLocal() as session:
        await get_or_create_user(session, message.from_user.id)
    await message.answer("Привет! /week — сводка, /mood N — настроение, /remind — напоминание.")
