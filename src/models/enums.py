from enum import StrEnum


class PowerSource(StrEnum):
    """Where the car takes its energy from."""
    PETROL = "Petrol"
    DIESEL = "Diesel"
    HYBRID = "Hybrid"
    ELECTRIC = "Electric"
    FLEX = "Flexible Fuel"
    NOT_SPECIFIED = "Not Specified"

    @classmethod
    def _missing_(cls, value: object) -> "PowerSource":
        # Vendor spellings -> canonical member
        vendor_names = {"gasoline": cls.PETROL, "unleaded": cls.PETROL, "electric/battery": cls.ELECTRIC}
        return vendor_names.get(str(value or "").strip().lower(), cls.NOT_SPECIFIED)


class Gearbox(StrEnum):
    """Gearbox family."""
    AUTO = "Automatic"
    MANUAL = "Manual"
    NOT_SPECIFIED = "Not Specified"

    @classmethod
    def _missing_(cls, value: object) -> "Gearbox":
        return cls.NOT_SPECIFIED


class RunCondition(StrEnum):
    """Whether the lot is drivable on the yard."""
    RUN_AND_DRIVE = "Run & Drive"
    STARTS = "Vehicle Starts"
    DOES_NOT_RUN = "Stationary"
    NOT_SPECIFIED = "Not Specified"

    @classmethod
    def _missing_(cls, value: object) -> "RunCondition":
        return cls.NOT_SPECIFIED


class OdoState(StrEnum):
    """Odometer reading reliability."""
    ACTUAL = "Actual"
    EXCEEDS_LIMITS = "Exempt"
    NOT_ACTUAL = "Not Actual"
    NOT_SPECIFIED = "Not Specified"

    @classmethod
    def _missing_(cls, value: object) -> "OdoState":
        return cls.NOT_SPECIFIED
