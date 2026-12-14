import asyncio
import time

from src.ingest import AsyncBatchLoader
from src.mappers import IaaiRowMapper


ARCHIVE = "data/iaai.zip"


async def run() -> None:
    print("--- IAAI lot pipeline starting ---")
    loader = AsyncBatchLoader(ARCHIVE, IaaiRowMapper())

    started = time.perf_counter()
    listings = await loader.load_all()
    elapsed = time.perf_counter() - started

    print(f"Pipeline finished in {elapsed:.2f}s -> {len(listings)} records loaded")
    stats = loader.summarize(listings)

    print("\n=== Portfolio snapshot ===")
    print(f"Listings processed: {stats['listings']}")
    print(f"Combined estimated value: ${stats['portfolio_value']:,.2f}")
    print(f"Listings with an active bid: {stats['open_bids']}")

    print("\nTop 5 brands:")
    for brand, count in stats["brand_ranking"].most_common(5):
        print(f"  {brand:<15} {count}")

    if listings:
        print("\nSample listing:")
        print(listings[0])


if __name__ == "__main__":
    asyncio.run(run())
