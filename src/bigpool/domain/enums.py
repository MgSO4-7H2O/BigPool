from __future__ import annotations

from enum import StrEnum


class TaskStatus(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    EXPIRED = "expired"
    DELETED = "deleted"


class ProductStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DELETED = "deleted"


class LogType(StrEnum):
    COMPLETE_TASK = "complete_task"
    BUY_PRODUCT = "buy_product"
    MANUAL_REDUCE_WATER = "manual_reduce_water"
    USE_ICE = "use_ice"
    USE_MELON = "use_melon"
    ADD_MELON = "add_melon"
    MONTHLY_SETTLEMENT = "monthly_settlement"

