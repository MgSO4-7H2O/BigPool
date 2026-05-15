from __future__ import annotations

from bigpool.domain.exceptions import BigPoolError
from bigpool.domain.money import format_amount, parse_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.database import Database
from bigpool.repositories.log_repository import LogRepository
from bigpool.repositories.melon_repository import MelonRepository
from bigpool.services.fridge_service import FridgeService
from bigpool.services.pool_service import PoolService
from bigpool.services.settlement_service import SettlementService


class FridgeViewModel:
    def __init__(self, db: Database):
        self._db = db
        self._app_state_repo = AppStateRepository()
        self._log_repo = LogRepository()
        self._melon_repo = MelonRepository()
        self._settlement = SettlementService(self._app_state_repo, self._log_repo)
        self._pool_service = PoolService(self._app_state_repo, self._log_repo, self._melon_repo, self._settlement)
        self._service = FridgeService(self._pool_service)

    def get_fridge_data(self) -> dict:
        with self._db.read_only() as conn:
            state = self._service.get_fridge_data(conn)
        return {
            "ice_blocks": format_amount(state.ice_blocks),
            "watermelons": format_amount(state.watermelons),
            "current_capacity": format_amount(state.current_capacity),
            "current_water": format_amount(state.current_water),
        }

    def use_ice(self, amount_text) -> dict:
        try:
            amount = parse_amount(amount_text)
            with self._db.transaction() as conn:
                self._service.use_ice(conn, amount)
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def use_watermelon(self, amount_text) -> dict:
        try:
            amount = parse_amount(amount_text)
            with self._db.transaction() as conn:
                self._service.use_watermelon(conn, amount)
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def add_watermelon(self, amount_text, source, note=None) -> dict:
        try:
            amount = parse_amount(amount_text)
            with self._db.transaction() as conn:
                self._service.add_watermelon(conn, amount, source, note)
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

