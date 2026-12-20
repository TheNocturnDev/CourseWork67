import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN
from database import init_db
from routers import start, menu, order, admin

async def main():
    if not BOT_TOKEN:
        raise RuntimeError("Добавьте BOT_TOKEN в файл .env")

    await init_db()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    # Каждый router отвечает за свою часть команд.
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(order.router)
    dp.include_router(admin.router)

    print("Бот пиццерии запущен.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
