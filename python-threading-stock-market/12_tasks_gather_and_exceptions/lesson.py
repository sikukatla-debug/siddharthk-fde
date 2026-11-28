"""Collect independent quotes even when one feed fails."""
import asyncio

QUOTES = {"HAL": 4200, "TCS": 3500}


async def quote(symbol: str) -> int:
    await asyncio.sleep(0)  # Yield to other ready tasks.
    if symbol not in QUOTES:
        raise LookupError(f"No replay data for {symbol}")
    return QUOTES[symbol]


async def main() -> None:
    symbols = ("HAL", "UNKNOWN", "TCS")
    tasks = [asyncio.create_task(quote(s), name=s) for s in symbols]
    # Results stay in input order. An error becomes an item to inspect.
    results = await asyncio.gather(*tasks, return_exceptions=True)
    for symbol, result in zip(symbols, results):
        if isinstance(result, BaseException):
            print(f"{symbol}: unavailable ({type(result).__name__})")
        else:
            print(f"{symbol}: INR {result}")
    assert results[0] == 4200 and isinstance(results[1], LookupError)
    assert results[2] == 3500

    # Default gather raises to its caller. A sibling may still be running.
    gate = asyncio.Event()

    async def slow_feed() -> int:
        await gate.wait()
        return await quote("TCS")

    sibling = asyncio.create_task(slow_feed())
    try:
        await asyncio.gather(quote("UNKNOWN"), sibling)
    except LookupError as error:
        print(f"Batch raised: {error}")
        assert not sibling.done()
    finally:
        gate.set()
        assert await sibling == 3500


if __name__ == "__main__":
    asyncio.run(main())
