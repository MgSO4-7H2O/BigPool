from __future__ import annotations

from bigpool.domain.exceptions import BigPoolError
from bigpool.domain.money import format_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.database import Database
from bigpool.repositories.log_repository import LogRepository
from bigpool.services.settlement_service import SettlementService
from bigpool.utils.time_utils import current_month


class MainViewModel:
    def __init__(self, db: Database):
        self._db = db
        self._app_state_repo = AppStateRepository()
        self._log_repo = LogRepository()
        self._settlement_service = SettlementService(self._app_state_repo, self._log_repo)

    def refresh(self) -> dict:
        return self.get_dashboard_data()

    def get_dashboard_data(self) -> dict:
        with self._db.read_only() as conn:
            state = self._app_state_repo.get(conn)

        pct = "0%"
        if state.current_capacity > 0:
            pct = f"{(state.current_water / state.current_capacity * 100):.0f}%"

        return {
            "current_water": format_amount(state.current_water),
            "current_capacity": format_amount(state.current_capacity),
            "ice_blocks": format_amount(state.ice_blocks),
            "watermelons": format_amount(state.watermelons),
            "water_percent": pct,
            "pending_settlement": self._settlement_service.is_pending(state),
            "current_month": current_month(),
            "last_settlement_month": state.last_settlement_month,
        }

    def is_pending_settlement(self) -> bool:
        with self._db.read_only() as conn:
            state = self._app_state_repo.get(conn)
        return self._settlement_service.is_pending(state)

    def get_settlement_preview(self) -> dict:
        with self._db.read_only() as conn:
            state = self._app_state_repo.get(conn)
        preview = self._settlement_service.get_preview(state)
        return {
            "will_add_to_water_from_ice": format_amount(preview["will_add_to_water_from_ice"]),
            "will_add_to_capacity_from_melon": format_amount(preview["will_add_to_capacity_from_melon"]),
            "current_water_reset_to": format_amount(preview["current_water_reset_to"]),
            "current_capacity_reset_to": format_amount(preview["current_capacity_reset_to"]),
        }

    def confirm_monthly_settlement(self) -> dict:
        try:
            with self._db.transaction() as conn:
                self._settlement_service.confirm_monthly_settlement(conn)
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def save_window_position(self, x: int, y: int) -> None:
        with self._db.transaction() as conn:
            self._app_state_repo.set_setting(conn, "window_x", str(int(x)))
            self._app_state_repo.set_setting(conn, "window_y", str(int(y)))

    def get_window_position(self) -> tuple[int, int] | None:
        with self._db.read_only() as conn:
            sx = self._app_state_repo.get_setting(conn, "window_x")
            sy = self._app_state_repo.get_setting(conn, "window_y")
        if sx is None or sy is None:
            return None
        try:
            return (int(sx), int(sy))
        except ValueError:
            return None

