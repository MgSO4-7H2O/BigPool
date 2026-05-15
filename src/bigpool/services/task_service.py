from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from bigpool.domain.enums import LogType, TaskStatus
from bigpool.domain.exceptions import CompletedTaskError, NotFoundError, ValidationError
from bigpool.domain.money import normalize_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.log_repository import LogRepository
from bigpool.repositories.task_repository import TaskRepository
from bigpool.utils.validators import require_text

from .settlement_service import SettlementService


class TaskService:
    def __init__(
        self,
        app_state_repo: AppStateRepository,
        task_repo: TaskRepository,
        log_repo: LogRepository,
        settlement_service: SettlementService,
    ):
        self._app_state_repo = app_state_repo
        self._task_repo = task_repo
        self._log_repo = log_repo
        self._settlement_service = settlement_service

    def list_pending_tasks(self, conn):
        return self._task_repo.list_pending(conn)

    def create_task(
        self,
        conn,
        *,
        title: str,
        reward_amount: Decimal,
        description: str | None,
        deadline: str | None,
    ) -> int:
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        title = require_text(title, "标题")
        if reward_amount <= 0:
            raise ValidationError("任务奖励金额必须大于 0.00。")
        return self._task_repo.create(conn, title, reward_amount, description, deadline)

    def complete_task(self, conn, task_id: int):
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        task = self._task_repo.get(conn, task_id)
        if task is None:
            raise NotFoundError("任务不存在。")
        if task.status != TaskStatus.PENDING:
            raise CompletedTaskError()

        before_json = self._app_state_repo.to_json(state)
        target_water = normalize_amount(state.current_water + task.reward_amount)
        if target_water <= state.current_capacity:
            new_state = replace(state, current_water=target_water)
        else:
            overflow = normalize_amount(target_water - state.current_capacity)
            new_state = replace(
                state,
                current_water=state.current_capacity,
                ice_blocks=normalize_amount(state.ice_blocks + overflow),
            )

        self._task_repo.mark_completed(conn, task_id)
        self._app_state_repo.update(conn, new_state)
        after_json = self._app_state_repo.to_json(new_state)
        self._log_repo.add(
            conn,
            type=LogType.COMPLETE_TASK,
            amount=task.reward_amount,
            related_task_id=task_id,
            before_state_json=before_json,
            after_state_json=after_json,
        )
        return new_state

    def delete_task(self, conn, task_id: int) -> None:
        task = self._task_repo.get(conn, task_id)
        if task is None:
            raise NotFoundError("任务不存在。")
        self._task_repo.soft_delete(conn, task_id)

