from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from bigpool.domain.enums import LogType
from bigpool.domain.exceptions import (
    InsufficientIceError,
    InsufficientWaterError,
    InsufficientWatermelonError,
    ValidationError,
)
from bigpool.domain.models import AppState
from bigpool.domain.money import normalize_amount
from bigpool.repositories.app_state_repository import AppStateRepository
from bigpool.repositories.log_repository import LogRepository
from bigpool.repositories.melon_repository import MelonRepository
from bigpool.utils.validators import require_text

from .settlement_service import SettlementService


class PoolService:
    def __init__(
        self,
        app_state_repo: AppStateRepository,
        log_repo: LogRepository,
        melon_repo: MelonRepository,
        settlement_service: SettlementService,
    ):
        self._app_state_repo = app_state_repo
        self._log_repo = log_repo
        self._melon_repo = melon_repo
        self._settlement_service = settlement_service

    def get_state(self, conn) -> AppState:
        return self._app_state_repo.get(conn)

    def manual_reduce_water(self, conn, amount: Decimal, reason: str) -> AppState:
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        reason = require_text(reason, "原因")
        if amount <= 0:
            raise ValidationError("减少金额必须大于 0.00。")
        if amount > state.current_water:
            raise InsufficientWaterError("当前水位不足，无法减少这么多。")

        before_json = self._app_state_repo.to_json(state)
        new_state = replace(state, current_water=normalize_amount(state.current_water - amount))
        self._app_state_repo.update(conn, new_state)
        after_json = self._app_state_repo.to_json(new_state)
        self._log_repo.add(
            conn,
            type=LogType.MANUAL_REDUCE_WATER,
            amount=amount,
            reason=reason,
            before_state_json=before_json,
            after_state_json=after_json,
        )
        return new_state

    def use_ice(self, conn, amount: Decimal) -> AppState:
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        if amount <= 0:
            raise ValidationError("使用冰砖金额必须大于 0.00。")
        if state.ice_blocks < amount:
            raise InsufficientIceError()

        target_water = normalize_amount(state.current_water + amount)
        before_json = self._app_state_repo.to_json(state)

        if target_water <= state.current_capacity:
            new_state = replace(
                state,
                current_water=target_water,
                ice_blocks=normalize_amount(state.ice_blocks - amount),
            )
        else:
            needed_melon = normalize_amount(target_water - state.current_capacity)
            if state.watermelons < needed_melon:
                raise InsufficientWatermelonError("水位将超过上限，需要更多西瓜以提升上限。")

            new_state = replace(
                state,
                current_water=target_water,
                current_capacity=target_water,
                ice_blocks=normalize_amount(state.ice_blocks - amount),
                watermelons=normalize_amount(state.watermelons - needed_melon),
            )

        self._app_state_repo.update(conn, new_state)
        after_json = self._app_state_repo.to_json(new_state)
        self._log_repo.add(
            conn,
            type=LogType.USE_ICE,
            amount=amount,
            before_state_json=before_json,
            after_state_json=after_json,
        )
        return new_state

    def use_watermelon(self, conn, amount: Decimal) -> AppState:
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        if amount <= 0:
            raise ValidationError("使用西瓜金额必须大于 0.00。")
        if state.watermelons < amount:
            raise InsufficientWatermelonError()

        before_json = self._app_state_repo.to_json(state)
        new_state = replace(
            state,
            watermelons=normalize_amount(state.watermelons - amount),
            current_capacity=normalize_amount(state.current_capacity + amount),
        )
        self._app_state_repo.update(conn, new_state)
        after_json = self._app_state_repo.to_json(new_state)
        self._log_repo.add(
            conn,
            type=LogType.USE_MELON,
            amount=amount,
            before_state_json=before_json,
            after_state_json=after_json,
        )
        return new_state

    def add_watermelon(self, conn, amount: Decimal, source: str, note: str | None) -> AppState:
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        source = require_text(source, "来源")
        if amount <= 0:
            raise ValidationError("添加西瓜金额必须大于 0.00。")

        before_json = self._app_state_repo.to_json(state)
        self._melon_repo.add_source(conn, amount, source, note)
        new_state = replace(state, watermelons=normalize_amount(state.watermelons + amount))
        self._app_state_repo.update(conn, new_state)
        after_json = self._app_state_repo.to_json(new_state)
        self._log_repo.add(
            conn,
            type=LogType.ADD_MELON,
            amount=amount,
            reason=source,
            before_state_json=before_json,
            after_state_json=after_json,
        )
        return new_state

    def update_initial_capacity(self, conn, amount: Decimal) -> AppState:
        state = self._app_state_repo.get(conn)
        self._settlement_service.require_settled(state)

        if amount < 0:
            raise ValidationError("初始水位上限不能为负数。")

        new_current_capacity = state.current_capacity
        new_current_water = state.current_water
        if new_current_capacity > amount:
            new_current_capacity = amount
        if new_current_water > new_current_capacity:
            new_current_water = new_current_capacity

        new_state = replace(
            state,
            initial_capacity=amount,
            current_capacity=new_current_capacity,
            current_water=new_current_water,
        )
        self._app_state_repo.update(conn, new_state)
        return new_state
