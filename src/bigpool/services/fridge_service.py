from __future__ import annotations

from decimal import Decimal

from bigpool.domain.models import AppState

from .pool_service import PoolService


class FridgeService:
    """
    冰箱模块不承载额外规则：只是把操作聚合到一个入口，便于 UI/VM 对接。
    """

    def __init__(self, pool_service: PoolService):
        self._pool_service = pool_service

    def get_fridge_data(self, conn) -> AppState:
        return self._pool_service.get_state(conn)

    def use_ice(self, conn, amount: Decimal) -> AppState:
        return self._pool_service.use_ice(conn, amount)

    def use_watermelon(self, conn, amount: Decimal) -> AppState:
        return self._pool_service.use_watermelon(conn, amount)

    def add_watermelon(self, conn, amount: Decimal, source: str, note: str | None) -> AppState:
        return self._pool_service.add_watermelon(conn, amount, source, note)

