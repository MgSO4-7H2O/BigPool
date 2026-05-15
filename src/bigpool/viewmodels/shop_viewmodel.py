from __future__ import annotations

from bigpool.domain.exceptions import BigPoolError
from bigpool.domain.money import parse_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.database import Database
from bigpool.repositories.log_repository import LogRepository
from bigpool.repositories.product_repository import ProductRepository
from bigpool.services.settlement_service import SettlementService
from bigpool.services.shop_service import ShopService


class ShopViewModel:
    def __init__(self, db: Database):
        self._db = db
        self._app_state_repo = AppStateRepository()
        self._product_repo = ProductRepository()
        self._log_repo = LogRepository()
        self._settlement = SettlementService(self._app_state_repo, self._log_repo)
        self._service = ShopService(self._app_state_repo, self._product_repo, self._log_repo, self._settlement)

    def list_active_products(self) -> list[dict]:
        with self._db.read_only() as conn:
            products = self._service.list_active_products(conn)
        return [
            {"id": p.id, "name": p.name, "price": f"{p.price:.2f}", "description": p.description or ""}
            for p in products
        ]

    def create_product(self, name, price_text, description=None) -> dict:
        try:
            price = parse_amount(price_text)
            with self._db.transaction() as conn:
                self._service.create_product(conn, name=name, price=price, description=description)
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def buy_product(self, product_id: int) -> dict:
        try:
            with self._db.transaction() as conn:
                self._service.buy_product(conn, int(product_id))
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

    def delete_product(self, product_id: int) -> dict:
        try:
            with self._db.transaction() as conn:
                self._service.delete_product(conn, int(product_id))
            return {"ok": True, "error": None}
        except BigPoolError as e:
            return {"ok": False, "error": str(e)}

