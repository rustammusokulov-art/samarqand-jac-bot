import aiosqlite
import os
from config import DB_PATH

async def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                language TEXT DEFAULT 'uz',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        await db.execute('''
            CREATE TABLE IF NOT EXISTS test_drive_leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                car_name TEXT,
                user_name TEXT,
                phone TEXT,
                preferred_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        await db.execute('''
            CREATE TABLE IF NOT EXISTS callback_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                user_name TEXT,
                phone TEXT,
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.commit()

async def get_user_language(user_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT language FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row and row[0]:
                return row[0]
            return 'uz'

async def set_user_language(user_id: int, language: str, username: str = "", full_name: str = ""):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO users (user_id, username, full_name, language)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
            language = excluded.language,
            username = excluded.username,
            full_name = excluded.full_name
        ''', (user_id, username, full_name, language))
        await db.commit()

async def add_test_drive_lead(user_id: int, car_name: str, user_name: str, phone: str, preferred_date: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO test_drive_leads (user_id, car_name, user_name, phone, preferred_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, car_name, user_name, phone, preferred_date))
        await db.commit()

async def add_callback_request(user_id: int, user_name: str, phone: str, message: str = ""):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO callback_requests (user_id, user_name, phone, message)
            VALUES (?, ?, ?, ?)
        ''', (user_id, user_name, phone, message))
        await db.commit()

async def get_total_users_count() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_all_user_ids() -> list[int]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users") as cursor:
            rows = await cursor.fetchall()
            return [r[0] for r in rows]
