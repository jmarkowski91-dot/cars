from unittest.mock import MagicMock, patch

import pytest

from src.ingest import AsyncBatchLoader
from src.mappers import IaaiRowMapper
from src.models.record import Record


@pytest.fixture
def listing() -> MagicMock:
    item = MagicMock()
    item.car.brand = "FORD"
    item.car.production_year = 2021
    item.sale.estimated_value = 500.0
    item.is_bid_open = True
    return item


class TestAsyncBatchLoader:

    @pytest.mark.asyncio
    async def test_missing_archive_returns_empty(self) -> None:
        loader = AsyncBatchLoader("no_such.zip", IaaiRowMapper())
        assert await loader.load_all() == []

    @pytest.mark.asyncio
    async def test_load_all_collects_from_members(self, listing: MagicMock) -> None:
        loader = AsyncBatchLoader("dummy.zip", MagicMock())

        with patch("src.ingest.Path.exists", return_value=True):
            with patch("src.ingest.zipfile.ZipFile") as zip_factory:
                archive = zip_factory.return_value
                archive.__enter__.return_value = archive
                archive.namelist.return_value = ["a.csv", "b.csv", "skip.txt"]
                with patch.object(loader, "_read_one_file") as reader:
                    reader.side_effect = [[listing], [listing, listing]]

                    result = await loader.load_all()

        assert len(result) == 3
        assert reader.call_count == 2
        reader.assert_any_call("a.csv")
        reader.assert_any_call("b.csv")
        assert "skip.txt" not in [call.args[0] for call in reader.call_args_list]

    def test_summarize(self, listing: MagicMock) -> None:
        stats = AsyncBatchLoader.summarize([listing, listing])

        assert stats["listings"] == 2
        assert stats["portfolio_value"] == 1000.0
        assert stats["open_bids"] == 2
        assert stats["brand_ranking"]["FORD"] == 2
        assert stats["year_ranking"][2021] == 2
