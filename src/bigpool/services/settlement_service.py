from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from bigpool.domain.enums import LogType
from bigpool.domain.exceptions import PendingSettlementError
from bigpool.domain.models import AppState
from bigpool.domain.money import normalize_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.log_repository import LogRepository
from bigpool.utils.time_utils import current_month


class SettlementService:
    def __init__(self, app_state_repo: AppStateRepository, log_repo: LogRepository):
        self._app_state_repo = app_state_repo
        self._log_repo = log_repo

    def is_pending(self, state: AppState) -> bool:
        return current_month() != state.last_settlement_month

    def require_settled(self, state: AppState) -> None:
        if self.is_pending(state):
            raise PendingSettlementError()

    def get_preview(self, state: AppState) -> dict:
        # UI 预览：用 Decimal 返回，ViewModel 再格式化
        return {
            "will_add_to_water_from_ice": state.ice_blocks,
            "will_add_to_capacity_from_melon": state.watermelons,
            "current_water_reset_to": Decimal("0.00"),
            "current_capacity_reset_to": state.initial_capacity,
        }

    def confirm_monthly_settlement(self, conn) -> AppState:
        state = self._app_state_repo.get(conn)
        if not self.is_pending(state):
            return state

        before_json = self._app_state_repo.to_json(state)
        new_state = replace(
            state,
            ice_blocks=normalize_amount(state.ice_blocks + state.current_water),
            watermelons=normalize_amount(state.watermelons + state.current_capacity),
            current_water=Decimal("0.00"),
            current_capacity=state.initial_capacity,
            last_settlement_month=current_month(),
        )
        self._app_state_repo.update(conn, new_state)
        after_json = self._app_state_repo.to_json(new_state)
        self._log_repo.add(
            conn,
            type=LogType.MONTHLY_SETTLEMENT,
            before_state_json=before_json,
            after_state_json=after_json,
        )
        return new_state

