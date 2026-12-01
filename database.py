import aiosqlite
from typing import Any


DEFAULT_MENU = [
    ("Маргарита", "Томатный соус, моцарелла, томаты", 55000),
    ("Пепперони", "Томатный соус, моцарелла, пепперони", 65000),
    ("Четыре сыра", "Моцарелла, чеддер, дорблю, пармезан", 75000),
    ("Гавайская", "Моцарелла, курица, ананас", 68000),
    ("Мясная", "Моцарелла, говядина, пепперони, томаты", 79000),
]


class Database:
    """Все операции SQLite собраны в одном классе."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.connection: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self.connection = await aiosqlite.connect(self.path)
        self.connection.row_factory = aiosqlite.Row
        await self.connection.execute("PRAGMA foreign_keys = ON")
        await self.connection.executescript("""
            CREATE TABLE IF NOT EXISTS customers (
                user_id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                username TEXT,
                phone TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL,
                price INTEGER NOT NULL CHECK(price > 0),
                available INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                comment TEXT DEFAULT '',
                total INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Новый',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES customers(user_id)
            );
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price INTEGER NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE
            );
        """)
        await self.connection.commit()

    async def close(self) -> None:
        if self.connection:
            await self.connection.close()
            self.connection = None

    def _db(self) -> aiosqlite.Connection:
        if self.connection is None:
            raise RuntimeError("Сначала вызовите connect()")
        return self.connection

    async def seed_menu(self) -> None:
        db = self._db()
        await db.executemany(
            "INSERT OR IGNORE INTO menu(name, description, price) VALUES (?, ?, ?)",
            DEFAULT_MENU,
        )
        await db.commit()

    async def get_menu(self) -> list[aiosqlite.Row]:
        cursor = await self._db().execute(
            "SELECT id, name, description, price FROM menu WHERE available=1 ORDER BY id"
        )
        return await cursor.fetchall()

    async def get_product(self, product_id: int) -> aiosqlite.Row | None:
        cursor = await self._db().execute(
            "SELECT id, name, description, price FROM menu WHERE id=? AND available=1",
            (product_id,),
        )
        return await cursor.fetchone()

    async def save_customer(self, user_id: int, full_name: str, username: str | None,
                            phone: str | None = None) -> None:
        await self._db().execute("""
            INSERT INTO customers(user_id, full_name, username, phone)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                full_name=excluded.full_name,
                username=excluded.username,
                phone=COALESCE(excluded.phone, customers.phone)
        """, (user_id, full_name, username, phone))
        await self._db().commit()

    async def create_order(self, user_id: int, customer_name: str, phone: str,
                           address: str, comment: str, items: list[dict[str, Any]]) -> int:
        db = self._db()
        total = sum(item["price"] * item["quantity"] for item in items)
        async with db.execute("BEGIN"):
            cursor = await db.execute("""
                INSERT INTO orders(user_id, customer_name, phone, address, comment, total)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, customer_name, phone, address, comment, total))
            order_id = cursor.lastrowid
            await db.executemany("""
                INSERT INTO order_items(order_id, product_name, quantity, unit_price)
                VALUES (?, ?, ?, ?)
            """, [
                (order_id, item["name"], item["quantity"], item["price"])
                for item in items
            ])
        await db.commit()
        await self.save_customer(user_id, customer_name, None, phone)
        return int(order_id)

    async def get_user_orders(self, user_id: int, limit: int = 10):
        cursor = await self._db().execute("""
            SELECT id, total, status, created_at
            FROM orders WHERE user_id=? ORDER BY id DESC LIMIT ?
        """, (user_id, limit))
        return await cursor.fetchall()

    async def get_order_details(self, order_id: int):
        cursor = await self._db().execute("""
            SELECT product_name, quantity, unit_price
            FROM order_items WHERE order_id=? ORDER BY id
        """, (order_id,))
        return await cursor.fetchall()

    async def get_all_orders(self, limit: int = 20):
        cursor = await self._db().execute("""
            SELECT id, user_id, customer_name, phone, address, total, status, created_at
            FROM orders ORDER BY id DESC LIMIT ?
        """, (limit,))
        return await cursor.fetchall()
