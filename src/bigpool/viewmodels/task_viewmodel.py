from __future__ import annotations

from bigpool.domain.exceptions import BigPoolError
from bigpool.domain.money import parse_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.database import Database
from bigpool.repositories.log_repository import LogRepository
from bigpool.repositories.task_repository import TaskRepository
from bigpool.services.settlement_service import SettlementService
from bigpool.services.task_service import TaskService


class TaskViewModel:
    def __init__(self, db: Database):
        self._db = db
        self._app_state_repo = AppStateRepository()
        self._task_repo = TaskRepository()
        self._log_repo = LogRepository()
        self._settlement = SettlementService(self._app_state_repo, self._log_repo)
        self._service = TaskService(self._app_state_repo, self._task_repo, self._log_repo, self._settlement)

    def list_pending_tasks(self) -> list[dict]:
        with self._db.read_only() as conn:
            tasks = self._service.list_pending_tasks(conn)
        return [
            {
                "id": t.id,
                "title": t.title,
                "reward_amount": f"{t.reward_amount:.2f}",
                "description": t.description or "",
            }
            for t in tasks
        ]

    def create_task(self, title, reward_amount_text, description=None, deadline=None) -> dict:
        try:
            amount = parse_amount(reward_amount_text)
            with self._db.transaction() as conn:
                self._service.create_task(
                    conn,
                    title=title,
                    reward_amount=amount,
                    description=description,
                    deadline=deadline,
                )
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def complete_task(self, task_id: int) -> dict:
        try:
            with self._db.transaction() as conn:
                self._service.complete_task(conn, int(task_id))
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def delete_task(self, task_id: int) -> dict:
        try:
            with self._db.transaction() as conn:
                self._service.delete_task(conn, int(task_id))
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

