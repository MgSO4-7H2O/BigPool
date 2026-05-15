from __future__ import annotations

from bigpool.domain.enums import TaskStatus
from bigpool.domain.models import Task
from bigpool.domain.money import amount_from_db_text, amount_to_db_text
from bigpool.utils.time_utils import now_iso, parse_iso


class TaskRepository:
    def list_pending(self, conn) -> list[Task]:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE status = ? AND deleted_at IS NULL ORDER BY id DESC;",
            (TaskStatus.PENDING.value,),
        ).fetchall()
        return [self._row_to_task(r) for r in rows]

    def get(self, conn, task_id: int) -> Task | None:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?;", (task_id,)).fetchone()
        return None if row is None else self._row_to_task(row)

    def create(self, conn, title: str, reward_amount, description: str | None, deadline: str | None) -> int:
        cur = conn.execute(
            """
            INSERT INTO tasks(title, description, reward_amount, deadline, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (
                title,
                description,
                amount_to_db_text(reward_amount),
                deadline,
                TaskStatus.PENDING.value,
                now_iso(),
            ),
        )
        return int(cur.lastrowid)

    def mark_completed(self, conn, task_id: int) -> None:
        conn.execute(
            """
            UPDATE tasks SET status = ?, completed_at = ?
            WHERE id = ?;
            """,
            (TaskStatus.COMPLETED.value, now_iso(), task_id),
        )

    def soft_delete(self, conn, task_id: int) -> None:
        conn.execute(
            "UPDATE tasks SET status = ?, deleted_at = ? WHERE id = ?;",
            (TaskStatus.DELETED.value, now_iso(), task_id),
        )

    def _row_to_task(self, row) -> Task:
        return Task(
            id=int(row["id"]),
            title=row["title"],
            description=row["description"],
            reward_amount=amount_from_db_text(row["reward_amount"]),
            deadline=row["deadline"],
            status=TaskStatus(row["status"]),
            created_at=parse_iso(row["created_at"]),
            completed_at=parse_iso(row["completed_at"]) if row["completed_at"] else None,
        )

