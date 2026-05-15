from __future__ import annotations

from bigpool.domain.money import amount_to_db_text
from bigpool.utils.time_utils import now_iso


class MelonRepository:
    def add_source(self, conn, amount, source: str, note: str | None) -> int:
        cur = conn.execute(
            """
            INSERT INTO melon_sources(amount, source, note, created_at)
            VALUES (?, ?, ?, ?);
            """,
            (amount_to_db_text(amount), source, note, now_iso()),
        )
        return int(cur.lastrowid)

