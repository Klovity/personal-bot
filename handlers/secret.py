from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()

SECRET_TRIGGER = "kyku"  # слово-триггер: в README не упоминаем


class SecretMode(StatesGroup):
    active = State()


@router.message(Command("secret"))
async def enter_secret(message, state: FSMContext):
    """Тайная команда: включает скрытый режим для владельца."""
    await state.set_state(SecretMode.active)
    await message.answer("🔒 Режим включён. Что скажешь?")


@router.message(SecretMode.active)
async def secret_handler(message, state: FSMContext):
    if message.text and message.text.lower() == SECRET_TRIGGER:
        await state.clear()
        await message.answer("Режим выключен")
        return
    # Скрытая логика: здесь владелец получает расширенный ответ
    await message.answer("🤫 Секретный режим: расширенная сводка и заметки доступны")
