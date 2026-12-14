from pydantic.dataclasses import dataclass

from src.models.car import Car
from src.models.sale import Sale


@dataclass
class Record:
    """Root aggregate: one lot on one sale, pairing car data with sale data."""
    car: Car
    sale: Sale

    @property
    def is_bid_open(self) -> bool:
        return self.sale.top_bid > 0
