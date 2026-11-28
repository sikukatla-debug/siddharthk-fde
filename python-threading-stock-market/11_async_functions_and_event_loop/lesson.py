"""Follow a quote request as it moves through the event loop."""
import asyncio


async def fetch_quote(symbol: str, events: list[str]) -> int:
    events.append(f"{symbol} started")
    # A cooperative wait stands in for the feed's network delay.
    await asyncio.sleep(0.01)
    events.append(f"{symbol} returned")
    return {"HAL": 4200, "TCS": 3500}[symbol]


async def main() -> None:
    events: list[str] = []
    request = fetch_quote("HAL", events)
    assert events == []  # Calling async def creates a coroutine; it hasn't run.
    price = await request
    print(f"HAL quote: INR {price}")
    assert events == ["HAL started", "HAL returned"]

    events.clear()
    # A task can make progress while the caller awaits a different operation.
    hal = asyncio.create_task(fetch_quote("HAL", events))
    tcs_price = await fetch_quote("TCS", events)
    hal_price = await hal
    assert {hal_price, tcs_price} == {4200, 3500}
    assert max(events.index(f"{s} started") for s in ("HAL", "TCS")) < min(
        events.index(f"{s} returned") for s in ("HAL", "TCS")
    )
    print("Overlapping requests:", " -> ".join(events))


if __name__ == "__main__":
    # Own one event loop for the whole replay.
    asyncio.run(main())
