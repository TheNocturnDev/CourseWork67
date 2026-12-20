import aiosqlite
from config import DB_PATH

MENU_ITEMS = [
    ("Маргарита", "Томатный соус, сыр моцарелла и базилик", 55000),
    ("Пепперони", "Томатный соус, моцарелла и пикантная колбаса", 70000),
    ("Четыре сыра", "Моцарелла, чеддер, дорблю и пармезан", 80000),
]

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL,
                price INTEGER NOT NULL
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT NOT NULL
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                total_price INTEGER NOT NULL,
                address TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Новый',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        for name, description, price in MENU_ITEMS:
            await db.execute(
                "INSERT OR IGNORE INTO menu (name, description, price) VALUES (?, ?, ?)",
                (name, description, price)
            )
        await db.commit()

async def get_menu():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, name, description, price FROM menu ORDER BY id"
        )
        return await cursor.fetchall()

async def get_menu_item(item_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, name, description, price FROM menu WHERE id = ?",
            (item_id,)
        )
        return await cursor.fetchone()

async def save_order(user, item, quantity: int, address: str):
    total = item[3] * quantity
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT OR REPLACE INTO customers
               (telegram_id, username, full_name) VALUES (?, ?, ?)""",
            (user.id, user.username, user.full_name)
        )
        await db.execute(
            """INSERT INTO orders
               (telegram_id, item_name, quantity, total_price, address)
               VALUES (?, ?, ?, ?, ?)""",
            (user.id, item[1], quantity, total, address)
        )
        await db.commit()
    return total

async def get_recent_orders(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """SELECT id, telegram_id, item_name, quantity, total_price,
                      address, status, created_at
               FROM orders ORDER BY id DESC LIMIT ?""",
            (limit,)
        )
        return await cursor.fetchall()
