from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from .enums import ProductStatus, TaskStatus


@dataclass(frozen=True)
class AppState:
    initial_capacity: Decimal
    current_capacity: Decimal
    current_water: Decimal
    ice_blocks: Decimal
    watermelons: Decimal
    last_settlement_month: str  # YYYY-MM
    updated_at: datetime


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    description: str | None
    reward_amount: Decimal
    deadline: str | None
    status: TaskStatus
    created_at: datetime
    completed_at: datetime | None


@dataclass(frozen=True)
class Product:
    id: int
    name: str
    price: Decimal
    description: str | None
    status: ProductStatus
    created_at: datetime
    updated_at: datetime

