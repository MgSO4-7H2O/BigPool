from __future__ import annotations


class BigPoolError(Exception):
    """业务异常基类（用于 UI 展示）。"""


class ValidationError(BigPoolError):
    pass


class InsufficientWaterError(BigPoolError):
    def __init__(self, message: str = "当前水位不足。"):
        super().__init__(message)


class InsufficientCapacityError(BigPoolError):
    def __init__(self, message: str = "当前水位上限不足，无法购买该商品。"):
        super().__init__(message)


class InsufficientIceError(BigPoolError):
    def __init__(self, message: str = "冰砖不足。"):
        super().__init__(message)


class InsufficientWatermelonError(BigPoolError):
    def __init__(self, message: str = "西瓜不足。"):
        super().__init__(message)


class PendingSettlementError(BigPoolError):
    def __init__(self, message: str = "检测到未确认的月初结算，请先完成结算确认。"):
        super().__init__(message)


class NotFoundError(BigPoolError):
    def __init__(self, message: str = "未找到对应的数据。"):
        super().__init__(message)


class InactiveProductError(BigPoolError):
    def __init__(self, message: str = "该商品不可购买。"):
        super().__init__(message)


class CompletedTaskError(BigPoolError):
    def __init__(self, message: str = "任务已完成或无法重复完成。"):
        super().__init__(message)

