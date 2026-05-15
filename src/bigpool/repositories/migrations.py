from __future__ import annotations

from bigpool.domain.money import amount_to_db_text
from bigpool.utils.time_utils import current_month, now_iso

from .database import Database


def migrate(db: Database) -> None:
    with db.transaction() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS app_state (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                initial_capacity TEXT NOT NULL,
                current_capacity TEXT NOT NULL,
                current_water TEXT NOT NULL,
                ice_blocks TEXT NOT NULL,
                watermelons TEXT NOT NULL,
                last_settlement_month TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                reward_amount TEXT NOT NULL,
                deadline TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                completed_at TEXT,
                deleted_at TEXT
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                deleted_at TEXT
            );

            CREATE TABLE IF NOT EXISTS transaction_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount TEXT,
                reason TEXT,
                related_task_id INTEGER,
                related_product_id INTEGER,
                before_state_json TEXT NOT NULL,
                after_state_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS melon_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount TEXT NOT NULL,
                source TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )

        row = conn.execute("SELECT id FROM app_state WHERE id = 1;").fetchone()
        if row is None:
            zero = amount_to_db_text(0)
            conn.execute(
                """
                INSERT INTO app_state (
                    id, initial_capacity, current_capacity, current_water,
                    ice_blocks, watermelons, last_settlement_month, updated_at
                ) VALUES (1, ?, ?, ?, ?, ?, ?, ?);
                """,
                (zero, zero, zero, zero, zero, current_month(), now_iso()),
            )

