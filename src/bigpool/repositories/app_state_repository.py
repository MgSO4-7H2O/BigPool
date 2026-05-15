from __future__ import annotations

import json
from dataclasses import asdict
from decimal import Decimal

from bigpool.domain.models import AppState
from bigpool.domain.money import amount_from_db_text, amount_to_db_text
from bigpool.utils.time_utils import now_iso, parse_iso


class AppStateRepository:
    def get(self, conn) -> AppState:
        row = conn.execute("SELECT * FROM app_state WHERE id = 1;").fetchone()
        return AppState(
            initial_capacity=amount_from_db_text(row["initial_capacity"]),
            current_capacity=amount_from_db_text(row["current_capacity"]),
            current_water=amount_from_db_text(row["current_water"]),
            ice_blocks=amount_from_db_text(row["ice_blocks"]),
            watermelons=amount_from_db_text(row["watermelons"]),
            last_settlement_month=row["last_settlement_month"],
            updated_at=parse_iso(row["updated_at"]),
        )

    def update(self, conn, state: AppState) -> None:
        conn.execute(
            """
            UPDATE app_state SET
                initial_capacity = ?,
                current_capacity = ?,
                current_water = ?,
                ice_blocks = ?,
                watermelons = ?,
                last_settlement_month = ?,
                updated_at = ?
            WHERE id = 1;
            """,
            (
                amount_to_db_text(state.initial_capacity),
                amount_to_db_text(state.current_capacity),
                amount_to_db_text(state.current_water),
                amount_to_db_text(state.ice_blocks),
                amount_to_db_text(state.watermelons),
                state.last_settlement_month,
                now_iso(),
            ),
        )

    def to_json(self, state: AppState) -> str:
        # 日志用：全部保存为两位小数字符串，便于回放与排查
        d = asdict(state)
        for k, v in list(d.items()):
            if isinstance(v, Decimal):
                d[k] = amount_to_db_text(v)
        d["updated_at"] = state.updated_at.isoformat(timespec="seconds")
        return json.dumps(d, ensure_ascii=False)

    # settings 表读写集中在这里，避免散落硬编码 key（ViewModel 只通过方法调用）
    def get_setting(self, conn, key: str) -> str | None:
        row = conn.execute("SELECT value FROM settings WHERE key = ?;", (key,)).fetchone()
        return None if row is None else str(row["value"])

    def set_setting(self, conn, key: str, value: str) -> None:
        conn.execute(
            """
            INSERT INTO settings(key, value, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at;
            """,
            (key, value, now_iso()),
        )

