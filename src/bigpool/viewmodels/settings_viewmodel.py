from __future__ import annotations

from bigpool.domain.exceptions import BigPoolError
from bigpool.domain.money import parse_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.database import Database
from bigpool.repositories.log_repository import LogRepository
from bigpool.repositories.melon_repository import MelonRepository
from bigpool.services.pool_service import PoolService
from bigpool.services.settlement_service import SettlementService
from bigpool.utils.paths import get_database_path


class SettingsViewModel:
    def __init__(self, db: Database):
        self._db = db
        self._app_state_repo = AppStateRepository()
        self._log_repo = LogRepository()
        self._melon_repo = MelonRepository()
        self._settlement = SettlementService(self._app_state_repo, self._log_repo)
        self._pool = PoolService(self._app_state_repo, self._log_repo, self._melon_repo, self._settlement)

    def get_settings(self) -> dict:
        with self._db.read_only() as conn:
            keep_bottom = self._app_state_repo.get_setting(conn, "keep_bottom") or "0"
        return {"keep_bottom": keep_bottom}

    def update_initial_capacity(self, amount_text) -> dict:
        try:
            amount = parse_amount(amount_text)
            with self._db.transaction() as conn:
                self._pool.update_initial_capacity(conn, amount)
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def get_database_path(self) -> str:
        return str(get_database_path())

    def save_setting(self, key, value) -> dict:
        try:
            with self._db.transaction() as conn:
                self._app_state_repo.set_setting(conn, str(key), str(value))
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def manual_reduce_water(self, amount_text: str, reason: str) -> dict:
        try:
            amount = parse_amount(amount_text)
            with self._db.transaction() as conn:
                self._pool.manual_reduce_water(conn, amount, reason)
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}
