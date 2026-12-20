from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import get_menu

async def menu_keyboard():
    items = await get_menu()
    rows = [
        [InlineKeyboardButton(text=f"{item[1]} — {item[3]:,} сум", callback_data=f"pizza:{item[0]}")]
        for item in items
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)

def confirm_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Подтвердить", callback_data="order:confirm"),
            InlineKeyboardButton(text="Отмена", callback_data="order:cancel"),
        ]
    ])
