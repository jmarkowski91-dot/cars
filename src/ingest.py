import asyncio
import csv
import io
import time
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.mappers import RowMapper
from src.models.record import Record



class AsyncBatchLoader:
    """Context for the RowMapper strategy: reads a ZIP of CSVs concurrently."""

    def __init__(self, archive_path: str, mapper: RowMapper) -> None:
        self._archive_path = archive_path
        self._mapper = mapper

    @property
    def archive_path(self) -> str:
        return self._archive_path

    def _read_one_file(self, member: str) -> List[Record]:
        try:
            with zipfile.ZipFile(self._archive_path) as archive:
                with archive.open(member) as raw:
                    reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
                    return [m for row in reader if (m := self._mapper.map_row(row, member))]
        except (OSError, zipfile.BadZipFile) as problem:
            print(f"[error] Cannot read member {member}: {problem}")
            return []

    async def load_all(self) -> List[Record]:
        path = Path(self._archive_path)
        if not path.exists():
            print(f"[error] Archive missing: {self._archive_path}")
            return []

        with zipfile.ZipFile(path) as archive:
            members = [m for m in archive.namelist() if m.lower().endswith(".csv")]

        print(f"Queued {len(members)} CSV members from {path.name}. Processing async...")
        batches = await asyncio.gather(*(asyncio.to_thread(self._read_one_file, m) for m in members))
        return [record for batch in batches for record in batch]

    @staticmethod
    def summarize(listings: List[Record]) -> Dict[str, Any]:
        brands = Counter(l.car.brand for l in listings if l.car.brand)
        years = Counter(l.car.production_year for l in listings if l.car.production_year)
        return {
            "listings": len(listings),
            "portfolio_value": sum(l.sale.estimated_value for l in listings),
            "open_bids": sum(1 for l in listings if l.is_bid_open),
            "brand_ranking": brands,
            "year_ranking": years,
        }
