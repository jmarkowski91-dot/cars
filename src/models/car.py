from typing import Optional

from pydantic import field_validator, ConfigDict
from pydantic.dataclasses import dataclass

from src.models.enums import Gearbox, OdoState, PowerSource, RunCondition


@dataclass(config=ConfigDict(arbitrary_types_allowed=True))
class EngineSpec:
    """Powertrain basics."""
    capacity: Optional[str]
    cylinders: Optional[str]
    power_source: PowerSource
    gearbox: Gearbox
    drivetrain: Optional[str]


@dataclass(config=ConfigDict(arbitrary_types_allowed=True))
class CarCondition:
    """Physical state of the lot."""
    mileage: Optional[int]
    mileage_state: OdoState
    run_condition: RunCondition
    main_damage: Optional[str]
    side_damage: Optional[str]
    loss_cause: Optional[str]
    airbags: Optional[str]
    has_keys: bool
    title_doc: Optional[str]

    @field_validator("mileage", mode="before")
    @classmethod
    def clean_mileage(cls, v: object) -> Optional[int]:
        if not v:
            return None
        digits = "".join(c for c in str(v) if c.isdigit())
        return int(digits) if digits else None

    @field_validator("has_keys", mode="before")
    @classmethod
    def detect_keys(cls, v: object) -> bool:
        return "available" in str(v).lower()

    @field_validator("mileage_state", mode="before")
    @classmethod
    def normalize_state(cls, v: object) -> Optional[str]:
        text = str(v or "").strip().lower()
        return {"actual": "Actual", "exempt": "Exempt", "not actual": "Not Actual"}.get(text)


@dataclass
class CarLook:
    """Visual characteristics."""
    paint: Optional[str]
    interior: Optional[str]
    body: Optional[str]
    subtype: Optional[str]


@dataclass
class CarRegistration:
    """Where the vehicle is registered / comes from."""
    market_country: Optional[str]
    origin_country: Optional[str]


@dataclass(config=ConfigDict(arbitrary_types_allowed=True))
class Car:
    """Vehicle aggregate."""
    vin: str
    production_year: int
    brand: str
    model_name: str
    trim: Optional[str]
    category: str

    engine: EngineSpec
    condition: CarCondition
    look: CarLook
    registration: CarRegistration

    @field_validator("production_year", mode="before")
    @classmethod
    def coerce_year(cls, v: object) -> int:
        try:
            return int(str(v).strip())
        except (TypeError, ValueError):
            return 0

    def short_label(self) -> str:
        return f"{self.production_year} {self.brand} {self.model_name}"
