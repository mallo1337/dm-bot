import asyncpg
from config import DATABASE_URL

class Database:
    def __init__(self):
        self.pool = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
        await self.create_tables()
        print("✅ Подключено к Aiven PostgreSQL")

    async def create_tables(self):
        async with self.pool.acquire() as conn:
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS players (
                    tg_id BIGINT PRIMARY KEY,
                    username TEXT,
                    display_name TEXT,
                    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    elo INT DEFAULT 1000,
                    matches INT DEFAULT 0,
                    kills INT DEFAULT 0,
                    deaths INT DEFAULT 0,
                    is_premium BOOLEAN DEFAULT FALSE,
                    notifications_enabled BOOLEAN DEFAULT TRUE
                )
            ''')
            print("✅ Таблицы созданы")

    async def register_player(self, tg_id: int, username: str = None):
        async with self.pool.acquire() as conn:
            await conn.execute('''
                INSERT INTO players (tg_id, username, display_name)
                VALUES ($1, $2, COALESCE($2, 'Игрок'))
                ON CONFLICT (tg_id) DO NOTHING
            ''', tg_id, username)

    async def get_player(self, tg_id: int):
        async with self.pool.acquire() as conn:
            return await conn.fetchrow("SELECT * FROM players WHERE tg_id = $1", tg_id)

    async def update_display_name(self, tg_id: int, new_name: str):
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE players SET display_name = $1 WHERE tg_id = $2",
                new_name, tg_id
            )

    async def toggle_notifications(self, tg_id: int):
        async with self.pool.acquire() as conn:
            current = await conn.fetchval(
                "SELECT notifications_enabled FROM players WHERE tg_id = $1", tg_id
            )
            new_val = not current
            await conn.execute(
                "UPDATE players SET notifications_enabled = $1 WHERE tg_id = $2",
                new_val, tg_id
            )
            return new_val