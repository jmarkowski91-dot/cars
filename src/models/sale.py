from datetime import datetime
from typing import Optional

from pydantic import field_validator, ConfigDict
from pydantic.dataclasses import dataclass

from src.present import LocalTimePresenter


@dataclass
class SaleSeller:
    """Who is selling the lot."""
    name: str
    kind: Optional[str]


@dataclass
class SaleRules:
    """Auction visibility rules."""
    public_viewing: bool
    timed_bidding: bool

    @field_validator("public_viewing", "timed_bidding", mode="before")
    @classmethod
    def yes_no_flag(cls, v: object) -> bool:
        return str(v or "").strip().upper() == "YES"


@dataclass
class SaleVenue:
    """Where and when the lot is handled."""
    intake_time: Optional[datetime]
    offsite_sale: bool
    sales_region: Optional[str]

    @field_validator("offsite_sale", mode="before")
    @classmethod
    def yes_no_flag(cls, v: object) -> bool:
        return str(v or "").strip().upper() == "YES"

    def __repr__(self) -> str:
        return LocalTimePresenter.render(self)


@dataclass
class LotSpot:
    """Physical placement inside the yard."""
    lane: Optional[str]
    spot_number: int
    aisle: Optional[str]
    stall: Optional[str]

    @field_validator("spot_number", mode="before")
    @classmethod
    def coerce_int(cls, v: object) -> int:
        try:
            return int(str(v).strip())
        except (TypeError, ValueError):
            return 0


@dataclass(config=ConfigDict(arbitrary_types_allowed=True))
class Sale:
    """Auction aggregate."""
    sale_datetime: datetime
    yard: str
    lot_number: int
    top_bid: float
    estimated_value: float

    seller: SaleSeller
    rules: SaleRules
    venue: SaleVenue
    spot: LotSpot

    currency: str = "USD"

    def __repr__(self) -> str:
        return LocalTimePresenter.render(self)

    @field_validator("top_bid", "estimated_value", mode="before")
    @classmethod
    def money_to_float(cls, v: object) -> float:
        if not v:
            return 0.0
        cleaned = "".join(c for c in str(v) if c.isdigit() or c == ".")
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

    @field_validator("lot_number", mode="before")
    @classmethod
    def coerce_int(cls, v: object) -> int:
        try:
            return int(str(v).strip())
        except (TypeError, ValueError):
            return 0
