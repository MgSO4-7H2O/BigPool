from __future__ import annotations

from bigpool.domain.exceptions import ValidationError


def require_text(value: str | None, field_name: str) -> str:
    if value is None or not str(value).strip():
        raise ValidationError(f"{field_name}不能为空。")
    return str(value).strip()

