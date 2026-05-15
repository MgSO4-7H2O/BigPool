from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError

_Q = Decimal("0.01")
_AMOUNT_RE = re.compile(r"^\s*(\d+)(?:\.(\d{1,2}))?\s*$")


def normalize_amount(amount: Decimal) -> Decimal:
    if not isinstance(amount, Decimal):
        try:
            amount = Decimal(str(amount))
        except (InvalidOperation, ValueError) as e:
            raise ValidationError("金额输入非法。") from e
    if amount.is_nan():
        raise ValidationError("金额输入非法。")
    if amount < 0:
        raise ValidationError("金额不能为负数。")
    return amount.quantize(_Q)


def parse_amount(text: str) -> Decimal:
    if text is None:
        raise ValidationError("金额不能为空。")
    m = _AMOUNT_RE.match(text)
    if not m:
        if isinstance(text, str) and "." in text:
            parts = text.strip().split(".", 1)
            if len(parts) == 2 and len(parts[1]) > 2 and parts[0].isdigit():
                raise ValidationError("金额小数位最多两位，请检查输入。")
        raise ValidationError("金额输入非法，请输入如 12 / 12.5 / 12.50。")

    whole, frac = m.group(1), m.group(2)
    s = whole if frac is None else f"{whole}.{frac}"
    try:
        return normalize_amount(Decimal(s))
    except InvalidOperation as e:
        raise ValidationError("金额输入非法。") from e


def format_amount(amount: Decimal) -> str:
    a = normalize_amount(amount)
    return f"¥{a:.2f}"


def amount_to_db_text(amount: Decimal) -> str:
    a = normalize_amount(amount)
    return f"{a:.2f}"


def amount_from_db_text(text: str) -> Decimal:
    if text is None:
        raise ValidationError("数据库金额字段为空。")
    try:
        return normalize_amount(Decimal(str(text)))
    except (InvalidOperation, ValueError) as e:
        raise ValidationError("数据库金额字段非法。") from e
