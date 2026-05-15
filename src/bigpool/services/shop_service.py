from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from bigpool.domain.enums import LogType, ProductStatus
from bigpool.domain.exceptions import (
    InactiveProductError,
    InsufficientCapacityError,
    InsufficientWaterError,
    NotFoundError,
    ValidationError,
)
from bigpool.domain.money import normalize_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.log_repository import LogRepository
from bigpool.repositories.product_repository import ProductRepository
from bigpool.utils.validators import require_text

from .settlement_service import SettlementService


class ShopService:
    def __init__(
        self,
        app_state_repo: AppStateRepository,
        product_repo: ProductRepository,
        log_repo: LogRepository,
        settlement_service: SettlementService,
    ):
        self._app_state_repo = app_state_repo
        self._product_repo = product_repo
        self._log_repo = log_repo
        self._settlement_service = settlement_service

    def list_active_products(self, conn):
        return self._product_repo.list_active(conn)

    def create_product(self, conn, *, name: str, price: Decimal, description: str | None) -> int:
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        name = require_text(name, "名称")
        if price <= 0:
            raise ValidationError("商品价格必须大于 0.00。")
        return self._product_repo.create(conn, name, price, description)

    def buy_product(self, conn, product_id: int):
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        product = self._product_repo.get(conn, product_id)
        if product is None:
            raise NotFoundError("商品不存在。")
        if product.status != ProductStatus.ACTIVE:
            raise InactiveProductError()
        if product.price <= 0:
            raise ValidationError("商品价格非法。")
        if state.current_capacity < product.price:
            raise InsufficientCapacityError()
        if state.current_water < product.price:
            raise InsufficientWaterError("当前水位不足，无法购买该商品。")

        before_json = self._app_state_repo.to_json(state)
        new_state = replace(
            state,
            current_water=normalize_amount(state.current_water - product.price),
            current_capacity=normalize_amount(state.current_capacity - product.price),
        )
        self._app_state_repo.update(conn, new_state)
        after_json = self._app_state_repo.to_json(new_state)
        self._log_repo.add(
            conn,
            type=LogType.BUY_PRODUCT,
            amount=product.price,
            related_product_id=product_id,
            before_state_json=before_json,
            after_state_json=after_json,
        )
        return new_state

    def delete_product(self, conn, product_id: int) -> None:
        product = self._product_repo.get(conn, product_id)
        if product is None:
            raise NotFoundError("商品不存在。")
        self._product_repo.soft_delete(conn, product_id)

