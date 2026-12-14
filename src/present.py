"""Presentation helpers: datetimes are stored in UTC and shown in local time."""
from dataclasses import fields, is_dataclass
from datetime import datetime
from typing import Any


class LocalTimePresenter:
    """Renders dataclass instances with every datetime converted to the local zone."""

    @staticmethod
    def render(obj: Any) -> str:
        if not is_dataclass(obj) or not isinstance(obj, object):
            return str(obj)

        parts = [
            f"{f.name}={LocalTimePresenter._format(getattr(obj, f.name))!r}"
            for f in fields(obj)
        ]
        return f"{type(obj).__name__}({', '.join(parts)})"

    @staticmethod
    def _format(value: Any) -> Any:
        if isinstance(value, datetime):
            return value.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
        return value
