import re
from datetime import datetime
from typing import Any, Dict, Optional
from zoneinfo import ZoneInfo

from src.mappers.base import RowMapper
from src.models.car import Car, CarCondition, CarLook, CarRegistration, EngineSpec
from src.models.enums import Gearbox, OdoState, PowerSource, RunCondition
from src.models.record import Record
from src.models.sale import LotSpot, Sale, SaleRules, SaleSeller, SaleVenue

# Offset abbreviation -> concrete zone used by the data vendor
ZONE_LOOKUP: Dict[str, ZoneInfo] = {
    "CST": ZoneInfo("US/Central"), "CDT": ZoneInfo("US/Central"),
    "EST": ZoneInfo("US/Eastern"), "EDT": ZoneInfo("US/Eastern"),
    "PST": ZoneInfo("US/Pacific"), "PDT": ZoneInfo("US/Pacific"),
    "MST": ZoneInfo("US/Mountain"), "MDT": ZoneInfo("US/Mountain"),
    "CET": ZoneInfo("Europe/Warsaw"), "CEST": ZoneInfo("Europe/Warsaw"),
    "CEDT": ZoneInfo("Europe/Warsaw"),
    "CET / CEST": ZoneInfo("Europe/Warsaw"),
    "CEDT / CEST": ZoneInfo("Europe/Warsaw"),
}

STAMP_PATTERN = re.compile(r"Sales_List_\d{4}(\d{4})")
STAMP_FORMAT = "%a %b %d %I:%M%p %Y"


class IaaiRowMapper(RowMapper):
    """Maps IAAI sales-list rows into Record objects."""

    @staticmethod
    def sale_year(source_file: str) -> int:
        found = STAMP_PATTERN.search(source_file)
        return int(found.group(1)) if found else datetime.now().year

    @staticmethod
    def to_utc(raw_stamp: str, year: int) -> Optional[datetime]:
        """Parse 'Mon Mar 04, 8:30am CST' style stamps into aware UTC datetimes."""
        if not isinstance(raw_stamp, str) or not raw_stamp:
            return None

        zone = ZoneInfo("UTC")
        for abbreviation in sorted(ZONE_LOOKUP, key=len, reverse=True):
            if abbreviation in raw_stamp:
                zone = ZONE_LOOKUP[abbreviation]
                raw_stamp = raw_stamp.replace(abbreviation, "")
                break

        try:
            naive = datetime.strptime(
                f"{raw_stamp.replace(',', '').strip()} {year}", STAMP_FORMAT
            )
        except ValueError:
            return None
        return naive.replace(tzinfo=zone).astimezone(ZoneInfo("UTC"))

    def map_row(self, row: Dict[str, Any], source_file: str) -> Optional[Record]:
        try:
            year = self.sale_year(source_file)
            return Record(
                car=self._map_car(row),
                sale=self._map_sale(row, year),
            )
        except Exception:
            print(f"[debug] Unmappable row in {source_file}: {list(row)[:4]}")
            return None

    @staticmethod
    def _map_car(row: Dict[str, Any]) -> Car:
        return Car(
            vin=row.get("Vin#", ""),
            production_year=row.get("Year", 0),
            brand=row.get("Make", ""),
            model_name=row.get("Model", ""),
            trim=row.get("Series Name"),
            category=row.get("Vehicle Type", "Not Specified"),
            engine=EngineSpec(
                capacity=row.get("Engine"),
                cylinders=row.get("Cylinders"),
                power_source=PowerSource(row.get("Fuel Type")),
                gearbox=Gearbox(row.get("Transmission Type")),
                drivetrain=row.get("Drive Line Type"),
            ),
            condition=CarCondition(
                mileage=row.get("Odometer"),
                mileage_state=OdoState(row.get("ODO Status")),
                run_condition=RunCondition(row.get("Start Code")),
                main_damage=row.get("Primary Damage"),
                side_damage=row.get("Secondary Damage"),
                loss_cause=row.get("Loss Type"),
                airbags=row.get("Air Bags"),
                has_keys=row.get("Key"),
                title_doc=row.get("Title/Sale Document"),
            ),
            look=CarLook(
                paint=row.get("Exterior Color"),
                interior=row.get("Interior Color"),
                body=row.get("Body Style"),
                subtype=row.get("Vehicle Subtype"),
            ),
            registration=CarRegistration(
                market_country=row.get("Country"),
                origin_country=row.get("Country of Origin"),
            ),
        )

    @staticmethod
    def _map_sale(row: Dict[str, Any], year: int) -> Sale:
        sale_dt = IaaiRowMapper.to_utc(row.get("Auction Date", ""), year) or datetime.now(ZoneInfo("UTC"))
        intake_dt = IaaiRowMapper.to_utc(row.get("New Inventory Time", ""), year)
        return Sale(
            sale_datetime=sale_dt,
            yard=row.get("Branch Name", ""),
            lot_number=row.get("Stock Number", 0),
            top_bid=row.get("Current Bid"),
            estimated_value=row.get("ACV"),
            seller=SaleSeller(name=row.get("Seller", ""), kind=row.get("Seller Type")),
            rules=SaleRules(
                public_viewing=row.get("Public"),
                timed_bidding=row.get("Timed Auction"),
            ),
            venue=SaleVenue(
                intake_time=intake_dt,
                offsite_sale=row.get("Offsite"),
                sales_region=row.get("Region"),
            ),
            spot=LotSpot(
                lane=row.get("Lane"),
                spot_number=row.get("Run"),
                aisle=row.get("Aisle"),
                stall=row.get("Stall"),
            ),
        )
