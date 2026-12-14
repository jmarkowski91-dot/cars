from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from src.mappers import IaaiRowMapper
from src.models.enums import Gearbox, OdoState, PowerSource, RunCondition
from src.models.record import Record


@pytest.fixture
def mapper() -> IaaiRowMapper:
    return IaaiRowMapper()


class TestStampParsing:

    @pytest.mark.parametrize(
        "filename, expected",
        [
            ("Sales_List_03042024 (12).csv", 2024),
            ("Sales_List_12012025 (3).csv", 2025),
            ("whatever.csv", datetime.now().year),
        ],
    )
    def test_sale_year(self, mapper: IaaiRowMapper, filename: str, expected: int) -> None:
        assert mapper.sale_year(filename) == expected

    def test_stamp_converted_to_utc(self, mapper: IaaiRowMapper) -> None:
        stamp = mapper.to_utc("Mon Mar 04, 8:30am CST", 2024)
        assert stamp is not None
        assert (stamp.hour, stamp.minute) == (14, 30)
        assert stamp.tzinfo == ZoneInfo("UTC")

    def test_stamp_without_zone_defaults_to_utc(self, mapper: IaaiRowMapper) -> None:
        stamp = mapper.to_utc("Fri Apr 04, 2:15pm", 2025)
        assert stamp is not None
        assert stamp.hour == 14
        assert stamp.tzinfo == ZoneInfo("UTC")

    def test_garbage_stamp_returns_none(self, mapper: IaaiRowMapper) -> None:
        assert mapper.to_utc("not a date", 2024) is None
        assert mapper.to_utc("", 2024) is None


class TestRowMapping:

    def test_full_row_maps_to_listing(self, mapper: IaaiRowMapper) -> None:
        row = {
            "Auction Date": "Mon Mar 04, 8:30am CST",
            "Branch Name": "New Castle",
            "Stock Number": "38577785",
            "Year": "2004",
            "Make": "CHEVROLET",
            "Model": "SILVERADO 1500",
            "Odometer": "162,022 mi",
            "Start Code": "Run & Drive",
            "Fuel Type": "Gasoline",
            "Transmission Type": "Automatic",
            "ODO Status": "Actual",
            "Key": "Key Available",
            "Current Bid": "$1,250 USD",
            "ACV": "$8,411 USD",
            "Public": "YES",
            "Offsite": "NO",
            "Run": "2",
        }
        listing = mapper.map_row(row, "Sales_List_03042024 (12).csv")

        assert isinstance(listing, Record)
        assert listing.car.short_label() == "2004 CHEVROLET SILVERADO 1500"
        assert listing.car.condition.mileage == 162022
        assert listing.car.condition.run_condition is RunCondition.RUN_AND_DRIVE
        assert listing.car.condition.has_keys is True
        assert listing.car.engine.power_source is PowerSource.PETROL
        assert listing.car.engine.gearbox is Gearbox.AUTO
        assert listing.sale.lot_number == 38577785
        assert listing.sale.estimated_value == 8411.0
        assert listing.sale.top_bid == 1250.0
        assert listing.sale.rules.public_viewing is True
        assert listing.sale.venue.offsite_sale is False
        assert listing.sale.spot.spot_number == 2
        assert listing.sale.sale_datetime.year == 2024
        assert listing.is_bid_open

    def test_unknown_enum_values_fall_back(self, mapper: IaaiRowMapper) -> None:
        row = {"Fuel Type": "Warp Drive", "Transmission Type": "???", "Start Code": "None", "ODO Status": "??"}
        listing = mapper.map_row(row, "Sales_List_01012025.csv")

        assert listing.car.engine.power_source is PowerSource.NOT_SPECIFIED
        assert listing.car.engine.gearbox is Gearbox.NOT_SPECIFIED
        assert listing.car.condition.run_condition is RunCondition.NOT_SPECIFIED
        assert listing.car.condition.mileage_state is OdoState.NOT_SPECIFIED

    def test_missing_money_fields_default_to_zero(self, mapper: IaaiRowMapper) -> None:
        listing = mapper.map_row({}, "Sales_List_01012025.csv")

        assert listing.sale.estimated_value == 0.0
        assert listing.sale.top_bid == 0.0
        assert not listing.is_bid_open
        assert listing.car.production_year == 0
