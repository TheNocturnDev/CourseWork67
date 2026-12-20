from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from database import get_menu

router = Router()

@router.message(Command("menu"))
async def show_menu(message: Message):
    items = await get_menu()
    if not items:
        await message.answer("Меню пока пустое.")
        return

    text = "🍕 <b>МЕНЮ ПИЦЦЕРИИ</b>\n\n"
    for _, name, description, price in items:
        text += f"<b>{name}</b>\n{description}\nЦена: {price:,} сум\n\n"
    await message.answer(text)
