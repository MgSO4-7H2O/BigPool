from __future__ import annotations

from bigpool.domain.enums import LogType
from bigpool.domain.money import amount_to_db_text
from bigpool.utils.time_utils import now_iso


class LogRepository:
    def add(
        self,
        conn,
        *,
        type: LogType,
        before_state_json: str,
        after_state_json: str,
        amount=None,
        reason: str | None = None,
        related_task_id: int | None = None,
        related_product_id: int | None = None,
    ) -> None:
        conn.execute(
            """
            INSERT INTO transaction_logs(
                type, amount, reason, related_task_id, related_product_id,
                before_state_json, after_state_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                type.value,
                amount_to_db_text(amount) if amount is not None else None,
                reason,
                related_task_id,
                related_product_id,
                before_state_json,
                after_state_json,
                now_iso(),
            ),
        )

