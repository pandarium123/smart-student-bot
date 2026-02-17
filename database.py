import aiosqlite
from datetime import datetime

DB_NAME = "students.db"


async def create_db():
    async with aiosqlite.connect(DB_NAME) as db:
        # Таблица пользователей
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                language TEXT DEFAULT 'ru',
                tariff TEXT DEFAULT 'free',
                tariff_expires TEXT DEFAULT '',
                requests_today INTEGER DEFAULT 0,
                total_requests INTEGER DEFAULT 0,
                referral_by INTEGER DEFAULT 0,
                referral_count INTEGER DEFAULT 0,
                bonus_requests INTEGER DEFAULT 0,
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица истории запросов
        await db.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                mode TEXT,
                question TEXT,
                answer TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица платежей
        await db.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                tariff TEXT,
                amount INTEGER,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица избранного
        await db.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                question TEXT,
                answer TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.commit()


async def add_user(user_id, username, first_name, referral_by=0):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT OR IGNORE INTO users 
            (user_id, username, first_name, referral_by)
            VALUES (?, ?, ?, ?)
        """, (user_id, username, first_name, referral_by))
        await db.commit()


async def get_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ) as cursor:
            return await cursor.fetchone()


async def update_requests(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users 
            SET requests_today = requests_today + 1,
                total_requests = total_requests + 1
            WHERE user_id = ?
        """, (user_id,))
        await db.commit()


async def reset_daily_requests():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET requests_today = 0")
        await db.commit()


async def get_user_requests(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
            "SELECT requests_today, tariff, bonus_requests FROM users WHERE user_id = ?",
            (user_id,)
        ) as cursor:
            return await cursor.fetchone()


async def get_total_users():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cursor:
            result = await cursor.fetchone()
            return result[0]


async def set_tariff(user_id, tariff, expires):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users 
            SET tariff = ?, tariff_expires = ?
            WHERE user_id = ?
        """, (tariff, expires, user_id))
        await db.commit()


async def save_history(user_id, mode, question, answer):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO history (user_id, mode, question, answer)
            VALUES (?, ?, ?, ?)
        """, (user_id, mode, question, answer))
        await db.commit()


async def get_history(user_id, limit=10):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
            "SELECT mode, question, answer, created_at FROM history "
            "WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        ) as cursor:
            return await cursor.fetchall()


async def save_favorite(user_id, question, answer):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO favorites (user_id, question, answer)
            VALUES (?, ?, ?)
        """, (user_id, question, answer))
        await db.commit()


async def get_favorites(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
            "SELECT id, question, answer FROM favorites "
            "WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        ) as cursor:
            return await cursor.fetchall()


async def delete_favorite(fav_id, user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM favorites WHERE id = ? AND user_id = ?",
            (fav_id, user_id)
        )
        await db.commit()


async def add_referral_bonus(referrer_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users 
            SET referral_count = referral_count + 1,
                bonus_requests = bonus_requests + 3
            WHERE user_id = ?
        """, (referrer_id,))
        await db.commit()


async def use_bonus_request(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users 
            SET bonus_requests = bonus_requests - 1
            WHERE user_id = ? AND bonus_requests > 0
        """, (user_id,))
        await db.commit()


async def save_payment(user_id, tariff, amount):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO payments (user_id, tariff, amount, status)
            VALUES (?, ?, ?, 'success')
        """, (user_id, tariff, amount))
        await db.commit()


async def get_all_users():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT user_id FROM users") as cursor:
            return await cursor.fetchall()


async def set_language(user_id, language):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET language = ? WHERE user_id = ?",
            (language, user_id)
        )
        await db.commit()


async def get_stats():
    async with aiosqlite.connect(DB_NAME) as db:
        stats = {}

        async with db.execute("SELECT COUNT(*) FROM users") as c:
            stats["total_users"] = (await c.fetchone())[0]

        async with db.execute(
            "SELECT COUNT(*) FROM users WHERE tariff != 'free'"
        ) as c:
            stats["paid_users"] = (await c.fetchone())[0]

        async with db.execute(
            "SELECT SUM(total_requests) FROM users"
        ) as c:
            result = await c.fetchone()
            stats["total_requests"] = result[0] or 0

        async with db.execute(
            "SELECT COUNT(*) FROM payments WHERE status = 'success'"
        ) as c:
            stats["total_payments"] = (await c.fetchone())[0]

        return stats