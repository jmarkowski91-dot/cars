from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from src.models.record import Record


class RowMapper(ABC):
    """Strategy interface: turns one raw CSV row into a typed listing."""

    @abstractmethod
    def map_row(self, row: Dict[str, Any], source_file: str) -> Optional[Record]:
        """Return an Record, or None when the row cannot be mapped."""
        raise NotImplementedError
