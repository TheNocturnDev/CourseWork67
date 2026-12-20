from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from config import ADMIN_ID
from database import get_recent_orders

router = Router()

@router.message(Command("orders"))
async def show_orders(message: Message):
    if not ADMIN_ID or message.from_user.id != ADMIN_ID:
        await message.answer("Эта команда доступна только администратору.")
        return

    orders = await get_recent_orders()
    if not orders:
        await message.answer("Заказов пока нет.")
        return

    text = "📋 <b>Последние заказы</b>\n\n"
    for order in orders:
        order_id, user_id, name, quantity, total, address, status, created = order
        text += (
            f"Заказ №{order_id} — {status}\n"
            f"Пользователь: {user_id}\n"
            f"{name} × {quantity}\n"
            f"Сумма: {total:,} сум\n"
            f"Адрес: {address}\n\n"
        )
    await message.answer(text)
