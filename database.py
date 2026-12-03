"""
Модуль базы данных SQLite
"""

import aiosqlite
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def init(self):
        """Инициализация таблиц БД"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id    INTEGER PRIMARY KEY,
                    username   TEXT,
                    full_name  TEXT,
                    is_admin   INTEGER DEFAULT 0,
                    is_active  INTEGER DEFAULT 1,
                    added_at   TEXT DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS posts (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id         INTEGER NOT NULL,
                    category        TEXT NOT NULL,
                    brand           TEXT NOT NULL,
                    model           TEXT NOT NULL,
                    storage         TEXT,
                    condition       TEXT NOT NULL,
                    kit             TEXT NOT NULL,
                    price           INTEGER NOT NULL,
                    photos          TEXT NOT NULL,
                    caption         TEXT NOT NULL,
                    status          TEXT DEFAULT 'pending',
                    scheduled_at    TEXT,
                    published_at    TEXT,
                    channel_msg_id  INTEGER,
                    job_id          TEXT,
                    created_at      TEXT DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS allowed_users (
                    user_id    INTEGER PRIMARY KEY,
                    added_by   INTEGER,
                    added_at   TEXT DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS access_requests (
                    user_id    INTEGER PRIMARY KEY,
                    status     TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS addresses (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    title      TEXT NOT NULL,
                    address    TEXT NOT NULL,
                    is_default INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT (datetime('now'))
                );
            """)
            await db.commit()
        logger.info("База данных инициализирована")

    # ── Users ──────────────────────────────────────────────────────────────

    async def upsert_user(self, user_id: int, username: str, full_name: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """INSERT INTO users (user_id, username, full_name)
                   VALUES (?, ?, ?)
                   ON CONFLICT(user_id) DO UPDATE SET
                       username  = excluded.username,
                       full_name = excluded.full_name""",
                (user_id, username, full_name)
            )
            await db.commit()

 async def is_allowed(self, user_id: int) -> bool:
    async with aiosqlite.connect(self.db_path) as db:
        # Проверяем в allowed_users
        cur = await db.execute(
            "SELECT 1 FROM allowed_users WHERE user_id=?",
            (user_id,)
        )
        if await cur.fetchone():
            return True
        # Проверяем активных пользователей с правами
        cur = await db.execute(
            "SELECT 1 FROM users WHERE user_id=? AND is_active=1 AND is_admin=1",
            (user_id,)
        )
        return bool(await cur.fetchone())

    async def is_admin(self, user_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "SELECT is_admin FROM users WHERE user_id=?", (user_id,)
            )
            row = await cur.fetchone()
            return bool(row and row[0])

    async def set_admin(self, user_id: int, value: bool):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE users SET is_admin=? WHERE user_id=?",
                (1 if value else 0, user_id)
            )
            await db.commit()

    async def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Найти пользователя по юзернейму (без @)"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM users WHERE LOWER(username)=LOWER(?)", (username,)
            )
            row = await cur.fetchone()
            return dict(row) if row else None

    async def add_allowed_user(self, user_id: int, added_by: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO allowed_users (user_id, added_by) VALUES (?, ?)",
                (user_id, added_by)
            )
            await db.commit()

    async def remove_allowed_user(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM allowed_users WHERE user_id=?", (user_id,)
            )
            await db.execute(
                "UPDATE users SET is_active=0 WHERE user_id=?", (user_id,)
            )
            await db.commit()

    async def get_admins(self) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT * FROM users WHERE is_admin=1")
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

    async def has_access_request(self, user_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "SELECT 1 FROM access_requests WHERE user_id=? AND status='pending'",
                (user_id,)
            )
            return bool(await cur.fetchone())

    async def create_access_request(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO access_requests (user_id, status) VALUES (?, 'pending')",
                (user_id,)
            )
            await db.commit()

    async def resolve_access_request(self, user_id: int, status: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE access_requests SET status=? WHERE user_id=?",
                (status, user_id)
            )
            await db.commit()

    async def get_all_users(self) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM users ORDER BY added_at DESC"
            )
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

    # ── Posts ──────────────────────────────────────────────────────────────

    async def create_post(
        self,
        user_id: int,
        category: str,
        brand: str,
        model: str,
        storage: Optional[str],
        condition: str,
        kit: str,
        price: int,
        photos: List[str],
        caption: str,
        status: str = "pending",
        scheduled_at: Optional[datetime] = None,
        job_id: Optional[str] = None,
    ) -> int:
        import json
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                """INSERT INTO posts
                   (user_id,category,brand,model,storage,condition,kit,
                    price,photos,caption,status,scheduled_at,job_id)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    user_id, category, brand, model, storage, condition, kit,
                    price, json.dumps(photos, ensure_ascii=False), caption, status,
                    scheduled_at.strftime("%Y-%m-%d %H:%M:%S") if scheduled_at else None,
                    job_id,
                )
            )
            await db.commit()
            return cur.lastrowid

    async def get_post(self, post_id: int) -> Optional[Dict]:
        import json
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT * FROM posts WHERE id=?", (post_id,))
            row = await cur.fetchone()
            if not row:
                return None
            d = dict(row)
            d["photos"] = json.loads(d["photos"])
            return d

    async def get_scheduled_posts(self) -> List[Dict]:
        import json
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM posts WHERE status='scheduled' ORDER BY scheduled_at"
            )
            rows = await cur.fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["photos"] = json.loads(d["photos"])
                result.append(d)
            return result

    async def get_user_posts(self, user_id: int, status: Optional[str] = None) -> List[Dict]:
        import json
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            if status:
                cur = await db.execute(
                    "SELECT * FROM posts WHERE user_id=? AND status=? ORDER BY created_at DESC",
                    (user_id, status)
                )
            else:
                cur = await db.execute(
                    "SELECT * FROM posts WHERE user_id=? ORDER BY created_at DESC",
                    (user_id,)
                )
            rows = await cur.fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["photos"] = json.loads(d["photos"])
                result.append(d)
            return result

    async def get_all_posts(self, status: Optional[str] = None) -> List[Dict]:
        import json
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            if status:
                cur = await db.execute(
                    "SELECT * FROM posts WHERE status=? ORDER BY created_at DESC",
                    (status,)
                )
            else:
                cur = await db.execute(
                    "SELECT * FROM posts ORDER BY created_at DESC"
                )
            rows = await cur.fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["photos"] = json.loads(d["photos"])
                result.append(d)
            return result

    async def update_post_status(
        self,
        post_id: int,
        status: str,
        channel_msg_id: Optional[int] = None,
        published_at: Optional[datetime] = None,
    ):
        async with aiosqlite.connect(self.db_path) as db:
            if channel_msg_id is not None:
                await db.execute(
                    """UPDATE posts SET status=?, channel_msg_id=?, published_at=?
                       WHERE id=?""",
                    (
                        status,
                        channel_msg_id,
                        published_at.strftime("%Y-%m-%d %H:%M:%S") if published_at else None,
                        post_id,
                    )
                )
            else:
                await db.execute(
                    "UPDATE posts SET status=? WHERE id=?",
                    (status, post_id)
                )
            await db.commit()

    async def update_post_schedule(self, post_id: int, scheduled_at: datetime, job_id: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE posts SET scheduled_at=?, job_id=?, status='scheduled' WHERE id=?",
                (scheduled_at.strftime("%Y-%m-%d %H:%M:%S"), job_id, post_id)
            )
            await db.commit()

    async def cancel_post(self, post_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE posts SET status='cancelled' WHERE id=?", (post_id,)
            )
            await db.commit()

    async def delete_post(self, post_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM posts WHERE id=?", (post_id,))
            await db.commit()

    # ── Addresses ──────────────────────────────────────────────────────────

    async def get_addresses(self) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM addresses ORDER BY is_default DESC, id ASC"
            )
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

    async def get_address(self, addr_id: int) -> Optional[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT * FROM addresses WHERE id=?", (addr_id,))
            row = await cur.fetchone()
            return dict(row) if row else None

    async def add_address(self, title: str, address: str) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "INSERT INTO addresses (title, address) VALUES (?, ?)",
                (title, address)
            )
            await db.commit()
            return cur.lastrowid

    async def set_default_address(self, addr_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE addresses SET is_default=0")
            await db.execute(
                "UPDATE addresses SET is_default=1 WHERE id=?", (addr_id,)
            )
            await db.commit()

    async def delete_address(self, addr_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM addresses WHERE id=?", (addr_id,))
            await db.commit()

    async def update_address(self, addr_id: int, title: str, address: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE addresses SET title=?, address=? WHERE id=?",
                (title, address, addr_id)
            )
            await db.commit()

    async def stats(self) -> Dict[str, Any]:
        async with aiosqlite.connect(self.db_path) as db:
            async def count(q, *a):
                cur = await db.execute(q, a)
                row = await cur.fetchone()
                return row[0] if row else 0

            return {
                "users":     await count("SELECT COUNT(*) FROM users"),
                "published": await count("SELECT COUNT(*) FROM posts WHERE status='published'"),
                "scheduled": await count("SELECT COUNT(*) FROM posts WHERE status='scheduled'"),
                "cancelled": await count("SELECT COUNT(*) FROM posts WHERE status='cancelled'"),
            }
